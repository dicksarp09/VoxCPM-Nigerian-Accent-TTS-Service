import requests
import argparse
import sys
from typing import Optional

BASE_URL = "https://your-app-name--voxcpm-tts-service.modal.run"


def generate_tts(
    text: str,
    output_path: str,
    cfg_value: float = 2.0,
    inference_timesteps: int = 10,
    normalize: bool = False,
    denoise: bool = False,
):
    """Generate speech from text"""
    url = f"{BASE_URL}/tts/generate"

    payload = {
        "text": text,
        "cfg_value": cfg_value,
        "inference_timesteps": inference_timesteps,
        "normalize": normalize,
        "denoise": denoise,
        "retry_badcase": True,
    }

    response = requests.post(url, json=payload)

    if response.status_code == 200:
        with open(output_path, "wb") as f:
            f.write(response.content)
        print(f"✓ Audio saved to {output_path}")
    else:
        print(f"✗ Error: {response.status_code}")
        print(response.text)
        sys.exit(1)


def clone_voice(
    text: str,
    prompt_audio_path: str,
    output_path: str,
    prompt_text: Optional[str] = None,
    cfg_value: float = 2.0,
    inference_timesteps: int = 10,
    denoise: bool = False,
):
    """Clone voice from audio file"""
    url = f"{BASE_URL}/tts/clone"

    files = {"prompt_audio": open(prompt_audio_path, "rb")}

    data = {
        "text": text,
        "prompt_text": prompt_text,
        "cfg_value": cfg_value,
        "inference_timesteps": inference_timesteps,
        "normalize": False,
        "denoise": denoise,
    }

    response = requests.post(url, files=files, data=data)
    files["prompt_audio"].close()

    if response.status_code == 200:
        with open(output_path, "wb") as f:
            f.write(response.content)
        print(f"✓ Cloned voice saved to {output_path}")
    else:
        print(f"✗ Error: {response.status_code}")
        print(response.text)
        sys.exit(1)


def generate_streaming(
    text: str, output_path: str, cfg_value: float = 2.0, inference_timesteps: int = 10
):
    """Generate speech with streaming"""
    url = f"{BASE_URL}/tts/stream"

    payload = {
        "text": text,
        "cfg_value": cfg_value,
        "inference_timesteps": inference_timesteps,
        "normalize": False,
        "denoise": False,
    }

    response = requests.post(url, json=payload, stream=True)

    if response.status_code == 200:
        with open(output_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        print(f"✓ Streamed audio saved to {output_path}")
    else:
        print(f"✗ Error: {response.status_code}")
        print(response.text)
        sys.exit(1)


def generate_batch(
    texts: list, output_dir: str, cfg_value: float = 2.0, inference_timesteps: int = 10
):
    """Generate speech for multiple texts"""
    import os

    url = f"{BASE_URL}/tts/batch"

    payload = {
        "texts": texts,
        "cfg_value": cfg_value,
        "inference_timesteps": inference_timesteps,
        "normalize": False,
        "denoise": False,
    }

    os.makedirs(output_dir, exist_ok=True)

    response = requests.post(url, json=payload)

    if response.status_code == 200:
        print(f"✓ Batch generation completed: {len(texts)} texts")
    else:
        print(f"✗ Error: {response.status_code}")
        print(response.text)
        sys.exit(1)


def check_health():
    """Check service health"""
    url = f"{BASE_URL}/health"
    response = requests.get(url)

    if response.status_code == 200:
        data = response.json()
        print("✓ Service is healthy")
        print(f"  Model: {data['model_id']}")
        print(f"  Sample Rate: {data['sample_rate']} Hz")
    else:
        print(f"✗ Service is unhealthy: {response.status_code}")
        sys.exit(1)


def get_metrics():
    """Get Prometheus metrics"""
    url = f"{BASE_URL}/metrics"
    response = requests.get(url)

    if response.status_code == 200:
        print(response.text)
    else:
        print(f"✗ Error: {response.status_code}")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="VoxCPM TTS Client")
    parser.add_argument("--url", default=BASE_URL, help="Base URL of the service")

    subparsers = parser.add_subparsers(dest="command", required=True)

    # Generate command
    gen_parser = subparsers.add_parser("generate", help="Generate speech from text")
    gen_parser.add_argument("text", help="Text to convert to speech")
    gen_parser.add_argument(
        "--output", "-o", required=True, help="Output audio file path"
    )
    gen_parser.add_argument("--cfg-value", type=float, default=2.0, help="CFG value")
    gen_parser.add_argument(
        "--timesteps", type=int, default=10, help="Inference timesteps"
    )
    gen_parser.add_argument(
        "--normalize", action="store_true", help="Enable normalization"
    )
    gen_parser.add_argument("--denoise", action="store_true", help="Enable denoising")

    # Clone command
    clone_parser = subparsers.add_parser("clone", help="Clone voice from audio")
    clone_parser.add_argument("text", help="Text to convert to speech")
    clone_parser.add_argument("--prompt", "-p", required=True, help="Prompt audio file")
    clone_parser.add_argument(
        "--output", "-o", required=True, help="Output audio file path"
    )
    clone_parser.add_argument("--prompt-text", help="Transcript of prompt audio")
    clone_parser.add_argument("--cfg-value", type=float, default=2.0, help="CFG value")
    clone_parser.add_argument(
        "--timesteps", type=int, default=10, help="Inference timesteps"
    )
    clone_parser.add_argument("--denoise", action="store_true", help="Enable denoising")

    # Stream command
    stream_parser = subparsers.add_parser("stream", help="Generate streaming speech")
    stream_parser.add_argument("text", help="Text to convert to speech")
    stream_parser.add_argument(
        "--output", "-o", required=True, help="Output audio file path"
    )
    stream_parser.add_argument("--cfg-value", type=float, default=2.0, help="CFG value")
    stream_parser.add_argument(
        "--timesteps", type=int, default=10, help="Inference timesteps"
    )

    # Batch command
    batch_parser = subparsers.add_parser("batch", help="Batch generate speech")
    batch_parser.add_argument("texts", nargs="+", help="Texts to convert")
    batch_parser.add_argument(
        "--output-dir", "-o", required=True, help="Output directory"
    )
    batch_parser.add_argument("--cfg-value", type=float, default=2.0, help="CFG value")
    batch_parser.add_argument(
        "--timesteps", type=int, default=10, help="Inference timesteps"
    )

    # Health check
    subparsers.add_parser("health", help="Check service health")

    # Metrics
    subparsers.add_parser("metrics", help="Get Prometheus metrics")

    args = parser.parse_args()

    global BASE_URL
    BASE_URL = args.url

    if args.command == "generate":
        generate_tts(
            args.text,
            args.output,
            args.cfg_value,
            args.timesteps,
            args.normalize,
            args.denoise,
        )
    elif args.command == "clone":
        clone_voice(
            args.text,
            args.prompt,
            args.output,
            args.prompt_text,
            args.cfg_value,
            args.timesteps,
            args.denoise,
        )
    elif args.command == "stream":
        generate_streaming(args.text, args.output, args.cfg_value, args.timesteps)
    elif args.command == "batch":
        generate_batch(args.texts, args.output_dir, args.cfg_value, args.timesteps)
    elif args.command == "health":
        check_health()
    elif args.command == "metrics":
        get_metrics()


if __name__ == "__main__":
    main()
