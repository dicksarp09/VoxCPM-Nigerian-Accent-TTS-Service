import os
import io
import json
import tempfile
import time
from typing import Optional, Union
import logging
from contextlib import contextmanager

import modal
import numpy as np
import soundfile as sf
from fastapi import FastAPI, HTTPException, File, UploadFile, Form
from fastapi.responses import Response, StreamingResponse
from pydantic import BaseModel, Field
from prometheus_client import (
    Counter,
    Histogram,
    Gauge,
    generate_latest,
    CONTENT_TYPE_LATEST,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_ID = os.getenv("MODEL_ID", "dicksonsarpong9/voxcpm_nigeria_accent")
CACHE_DIR = "/model_cache"
ZIPENHANCER_ID = "iic/speech_zipenhancer_ans_multiloss_16k_base"

prom_request_count = Counter(
    "voxcpm_requests_total", "Total requests", ["method", "status"]
)

prom_request_duration = Histogram(
    "voxcpm_request_duration_seconds", "Request duration", ["method"]
)

prom_active_requests = Gauge("voxcpm_active_requests", "Active requests")

prom_audio_duration = Histogram(
    "voxcpm_audio_duration_seconds", "Generated audio duration"
)

prom_generation_time = Histogram(
    "voxcpm_generation_time_seconds", "Time to generate audio", ["type"]
)

# Model is baked into the image during build
image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("ffmpeg", "git", "wget", "build-essential")
    .pip_install(
        "fastapi",
        "uvicorn[standard]",
        "pydantic",
        "soundfile",
        "numpy",
        "huggingface-hub>=0.19.0",
        "transformers>=4.36.0",
        "accelerate",
        "torch>=2.1.0",
        "torchaudio",
        "modelscope",
        "prometheus-client",
        "orjson",
    )
    .pip_install("voxcpm")
    .run_commands(
        f"mkdir -p {CACHE_DIR}",
        f"python -c \"from huggingface_hub import snapshot_download; snapshot_download('{MODEL_ID}', local_dir='{CACHE_DIR}', local_dir_use_symlinks=False)\" && echo 'Model downloaded from HuggingFace'",
        f"python -c \"from modelscope import snapshot_download; snapshot_download('{ZIPENHANCER_ID}')\" && echo 'ZipEnhancer downloaded'",
    )
)

app = modal.App("voxcpm-tts-service")


@app.cls(
    image=image,
    gpu="H100",
    timeout=600,
    scaledown_window=300,
)
class VoxCPMModel:
    @modal.enter()
    def load_model(self):
        self.model = None
        self._load_model()

    def _load_model(self):
        logger.info(f"Loading VoxCPM model from {CACHE_DIR}")
        start_time = time.time()

        from voxcpm import VoxCPM
        from voxcpm.model.voxcpm import LoRAConfig

        # Load LoRA config and weights from downloaded HuggingFace model
        lora_config_path = os.path.join(CACHE_DIR, "lora_config.json")
        lora_weights_path = os.path.join(CACHE_DIR, "lora_weights.safetensors")

        if os.path.exists(lora_config_path) and os.path.exists(lora_weights_path):
            logger.info("Loading model with LoRA weights for Nigerian accent")

            with open(lora_config_path) as f:
                lora_info = json.load(f)

            logger.info(f"LoRA config: {lora_info}")

            lora_cfg = LoRAConfig(**lora_info["lora_config"])

            self.model = VoxCPM.from_pretrained(
                hf_model_id=MODEL_ID,  # Download base model from HF
                lora_config=lora_cfg,
                lora_weights_path=lora_weights_path,  # Use downloaded LoRA weights
            )
            logger.info("✓ Model loaded with LoRA weights (accent enabled)")
        else:
            logger.warning("LoRA files not found, loading base model only (no accent)")
            logger.info(f"Missing: {lora_config_path} or {lora_weights_path}")
            self.model = VoxCPM.from_pretrained(CACHE_DIR)

        load_time = time.time() - start_time
        logger.info(f"Model loaded in {load_time:.2f} seconds")

    @contextmanager
    def track_prometheus(self, method_name: str):
        prom_active_requests.inc()
        start_time = time.time()
        try:
            yield
        finally:
            duration = time.time() - start_time
            prom_request_duration.labels(method=method_name).observe(duration)
            prom_active_requests.dec()

    @modal.method()
    def list_files(self) -> dict:
        try:
            return {
                "files": os.listdir(CACHE_DIR),
                "model_methods": [m for m in dir(self.model) if not m.startswith("_")],
            }
        except Exception as e:
            return {"error": str(e)}

    @modal.method()
    def health_check(self) -> dict:
        return {
            "status": "healthy",
            "model_id": MODEL_ID,
            "sample_rate": self.model.tts_model.sample_rate,
        }

    @modal.method()
    def generate(
        self,
        text: str,
        prompt_wav_path: Optional[str] = None,
        prompt_text: Optional[str] = None,
        cfg_value: float = 2.0,
        inference_timesteps: int = 10,
        normalize: bool = False,
        denoise: bool = False,
        retry_badcase: bool = True,
    ) -> bytes:
        with self.track_prometheus("generate"):
            generation_start = time.time()

            logger.info(f"Generating speech for text: {text[:100]}...")

            try:
                wav = self.model.generate(
                    text=text,
                    prompt_wav_path=prompt_wav_path,
                    prompt_text=prompt_text,
                    cfg_value=cfg_value,
                    inference_timesteps=inference_timesteps,
                    normalize=normalize,
                    denoise=denoise,
                    retry_badcase=retry_badcase,
                    retry_badcase_max_times=3,
                    retry_badcase_ratio_threshold=6.0,
                )

                generation_time = time.time() - generation_start
                prom_generation_time.labels(type="non_streaming").observe(
                    generation_time
                )

                audio_duration = len(wav) / self.model.tts_model.sample_rate
                prom_audio_duration.observe(audio_duration)

                logger.info(
                    f"Generated {audio_duration:.2f}s audio in {generation_time:.2f}s"
                )

                buffer = io.BytesIO()
                sf.write(buffer, wav, self.model.tts_model.sample_rate, format="WAV")
                buffer.seek(0)
                return buffer.getvalue()

            except Exception as e:
                logger.error(f"Generation failed: {str(e)}")
                raise

    @modal.method()
    def generate_streaming(
        self,
        text: str,
        prompt_wav_path: Optional[str] = None,
        prompt_text: Optional[str] = None,
        cfg_value: float = 2.0,
        inference_timesteps: int = 10,
        normalize: bool = False,
        denoise: bool = False,
    ):
        with self.track_prometheus("generate_streaming"):
            generation_start = time.time()
            total_samples = 0

            logger.info(f"Streaming generation for text: {text[:100]}...")

            try:
                chunks = []
                for chunk in self.model.generate_streaming(
                    text=text,
                    prompt_wav_path=prompt_wav_path,
                    prompt_text=prompt_text,
                    cfg_value=cfg_value,
                    inference_timesteps=inference_timesteps,
                    normalize=normalize,
                    denoise=denoise,
                ):
                    total_samples += len(chunk)
                    chunks.append(chunk)

                    buffer = io.BytesIO()
                    sf.write(
                        buffer, chunk, self.model.tts_model.sample_rate, format="WAV"
                    )
                    buffer.seek(0)
                    yield buffer.getvalue()

                generation_time = time.time() - generation_start
                audio_duration = total_samples / self.model.tts_model.sample_rate
                prom_generation_time.labels(type="streaming").observe(generation_time)
                prom_audio_duration.observe(audio_duration)

                logger.info(
                    f"Streamed {audio_duration:.2f}s audio in {generation_time:.2f}s"
                )

            except Exception as e:
                logger.error(f"Streaming generation failed: {str(e)}")
                raise

    @modal.method()
    def generate_batch(
        self,
        texts: list[str],
        prompt_wav_path: Optional[str] = None,
        prompt_text: Optional[str] = None,
        cfg_value: float = 2.0,
        inference_timesteps: int = 10,
        normalize: bool = False,
        denoise: bool = False,
    ) -> list[bytes]:
        with self.track_prometheus("generate_batch"):
            logger.info(f"Batch generation for {len(texts)} texts")

            results = []
            for i, text in enumerate(texts):
                logger.info(f"Processing item {i + 1}/{len(texts)}")
                result = self.generate(
                    text=text,
                    prompt_wav_path=prompt_wav_path,
                    prompt_text=prompt_text,
                    cfg_value=cfg_value,
                    inference_timesteps=inference_timesteps,
                    normalize=normalize,
                    denoise=denoise,
                )
                results.append(result)

            return results


@app.function(
    image=image,
    timeout=600,
    min_containers=1,
)
@modal.asgi_app()
def fastapi_app():
    fastapi = FastAPI(
        title="VoxCPM TTS Service",
        description="High-performance text-to-speech using VoxCPM on Modal",
        version="1.0.0",
    )

    # Get a reference to the Modal class for making remote calls
    model = VoxCPMModel()

    class TTSRequest(BaseModel):
        text: str = Field(..., min_length=1, max_length=10000)
        cfg_value: float = Field(default=2.0, ge=0.0, le=10.0)
        inference_timesteps: int = Field(default=10, ge=1, le=50)
        normalize: bool = False
        denoise: bool = False
        retry_badcase: bool = True
        prompt_text: Optional[str] = Field(None, max_length=5000)

    class BatchTTSRequest(BaseModel):
        texts: list[str] = Field(..., min_length=1, max_length=50)
        cfg_value: float = Field(default=2.0, ge=0.0, le=10.0)
        inference_timesteps: int = Field(default=10, ge=1, le=50)
        normalize: bool = False
        denoise: bool = False
        prompt_text: Optional[str] = Field(None, max_length=5000)

    @fastapi.get("/debug/files")
    async def debug_files():
        return await model.list_files.remote.aio()

    @fastapi.get("/health")
    async def health_check():
        prom_request_count.labels(method="health", status="success").inc()
        return await model.health_check.remote.aio()

    @fastapi.get("/metrics")
    async def metrics():
        prom_request_count.labels(method="metrics", status="success").inc()
        return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)

    @fastapi.post("/tts/generate")
    async def generate_tts(request: TTSRequest):
        prom_request_count.labels(method="tts_generate", status="attempt").inc()
        try:
            audio_data = await model.generate.remote.aio(
                text=request.text,
                prompt_wav_path=None,
                prompt_text=None,  # prompt_text requires prompt_wav_path
                cfg_value=request.cfg_value,
                inference_timesteps=request.inference_timesteps,
                normalize=request.normalize,
                denoise=request.denoise,
                retry_badcase=request.retry_badcase,
            )
            prom_request_count.labels(method="tts_generate", status="success").inc()
            return Response(
                content=audio_data,
                media_type="audio/wav",
                headers={
                    "Content-Disposition": 'attachment; filename="generated_speech.wav"'
                },
            )
        except Exception as e:
            prom_request_count.labels(method="tts_generate", status="error").inc()
            raise HTTPException(status_code=500, detail=str(e))

    @fastapi.post("/tts/clone")
    async def clone_voice(
        text: str = Form(...),
        prompt_audio: UploadFile = File(...),
        prompt_text: Optional[str] = Form(None),
        cfg_value: float = Form(2.0),
        inference_timesteps: int = Form(10),
        normalize: bool = Form(False),
        denoise: bool = Form(False),
    ):
        prom_request_count.labels(method="tts_clone", status="attempt").inc()
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_file:
                tmp_file.write(await prompt_audio.read())
                tmp_path = tmp_file.name

            audio_data = await model.generate.remote.aio(
                text=text,
                prompt_wav_path=tmp_path,
                prompt_text=prompt_text,
                cfg_value=cfg_value,
                inference_timesteps=inference_timesteps,
                normalize=normalize,
                denoise=denoise,
                retry_badcase=True,
            )

            os.unlink(tmp_path)
            prom_request_count.labels(method="tts_clone", status="success").inc()
            return Response(
                content=audio_data,
                media_type="audio/wav",
                headers={
                    "Content-Disposition": f'attachment; filename="cloned_{prompt_audio.filename}"'
                },
            )
        except Exception as e:
            prom_request_count.labels(method="tts_clone", status="error").inc()
            raise HTTPException(status_code=500, detail=str(e))

    @fastapi.post("/tts/stream")
    async def generate_streaming(request: TTSRequest):
        prom_request_count.labels(method="tts_stream", status="attempt").inc()

        async def audio_generator():
            try:
                async for chunk in model.generate_streaming.remote_gen.aio(
                    text=request.text,
                    prompt_wav_path=None,
                    prompt_text=None,  # prompt_text requires prompt_wav_path
                    cfg_value=request.cfg_value,
                    inference_timesteps=request.inference_timesteps,
                    normalize=request.normalize,
                    denoise=request.denoise,
                ):
                    yield chunk
                prom_request_count.labels(method="tts_stream", status="success").inc()
            except Exception as e:
                prom_request_count.labels(method="tts_stream", status="error").inc()
                raise

        return StreamingResponse(audio_generator(), media_type="audio/wav")

    @fastapi.post("/tts/batch")
    async def generate_batch(request: BatchTTSRequest):
        prom_request_count.labels(method="tts_batch", status="attempt").inc()
        try:
            results = await model.generate_batch.remote.aio(
                texts=request.texts,
                prompt_wav_path=None,
                prompt_text=None,  # prompt_text requires prompt_wav_path
                cfg_value=request.cfg_value,
                inference_timesteps=request.inference_timesteps,
                normalize=request.normalize,
                denoise=request.denoise,
            )
            prom_request_count.labels(method="tts_batch", status="success").inc()
            return {"status": "success", "count": len(results)}
        except Exception as e:
            prom_request_count.labels(method="tts_batch", status="error").inc()
            raise HTTPException(status_code=500, detail=str(e))

    @fastapi.get("/")
    async def root():
        return {
            "service": "VoxCPM TTS",
            "version": "1.0.0",
            "endpoints": {
                "/health": "Health check",
                "/metrics": "Prometheus metrics",
                "/tts/generate": "Generate speech (POST)",
                "/tts/clone": "Voice cloning (POST)",
                "/tts/stream": "Streaming generation (POST)",
                "/tts/batch": "Batch generation (POST)",
            },
        }

    return fastapi


if __name__ == "__main__":
    app.deploy("voxcpm-tts")
