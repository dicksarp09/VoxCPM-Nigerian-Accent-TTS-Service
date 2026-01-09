# VoxCPM Nigerian Accent TTS Service

High-performance text-to-speech deployment using VoxCPM finetuned for Nigerian accent on Modal with H100 GPU, FastAPI, and observability.

## Features

- **Nigerian Accent Model**: Finetuned VoxCPM model specifically trained for Nigerian English
- **High-Performance GPU**: Deployed on H100 GPU for fast inference
- **Multiple Generation Modes**: Non-streaming, streaming, and batch processing
- **Voice Cloning**: Support for voice cloning from audio samples
- **Optimization Techniques**:
  - Model caching with HuggingFace integration
  - Request batching
  - Streaming support for low latency
  - Configurable quality/speed tradeoffs
- **Observability**:
  - Prometheus metrics for monitoring
  - Structured logging
  - Request tracking
  - Performance metrics (generation time, audio duration)
- **FastAPI**: RESTful API with automatic documentation

## Model Information

- **Model ID**: `dicksonsarpong9/voxcpm_nigeria_accent`
- **Base Model**: openbmb/VoxCPM1.5
- **LoRA Configuration**: 
  - Rank (r): 64
  - Alpha: 32
  - Dropout: 0.05
  - Target modules: q_proj, v_proj, k_proj, o_proj (for both LM and DiT)
- **Model Size**: ~1.67 GB

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Deploy to Modal

**Windows:**
```bash
deploy.bat
```

**Linux/Mac:**
```bash
chmod +x deploy.sh
./deploy.sh
```

Or manually:
```bash
modal deploy app.py
```

### 3. Get Your Service URL

After deployment, Modal will show your URL like:
```
https://voicebreeze--voxcpm-tts-service-fastapi-app.modal.run
```

### 4. Test the Service

Update `BASE_URL` in `client.py` with your Modal app URL.

#### Check Health
```bash
python client.py health
```

#### Generate Speech
```bash
python client.py generate "Hello, this is VoxCPM!" -o output.wav
```

#### Test Nigerian Accent
```bash
python test_accent.py
```

## Usage Examples

### Generate Speech with Custom Parameters

```bash
python client.py generate "Hello world" -o output.wav \
  --cfg-value 3.0 \
  --timesteps 20 \
  --denoise
```

### Voice Cloning

```bash
python client.py clone "Hello, this is my cloned voice" \
  -p reference_audio.wav \
  -o cloned_output.wav \
  --prompt-text "Transcript of reference audio"
```

### Streaming Generation

```bash
python client.py stream "This text will be streamed" -o output.wav
```

### Batch Processing

```bash
python client.py batch "First text" "Second text" "Third text" -o outputs/
```

### Get Metrics

```bash
python client.py metrics
```

## API Endpoints

### `GET /`
Service information and available endpoints.

### `GET /health`
Health check endpoint. Returns service status and model info.

**Response:**
```json
{
  "status": "healthy",
  "model_id": "dicksonsarpong9/voxcpm_nigeria_accent",
  "sample_rate": 24000
}
```

### `GET /metrics`
Prometheus metrics endpoint for monitoring.

### `GET /debug/files`
Debug endpoint to see files in model cache and available model methods.

### `POST /tts/generate`
Generate speech from text.

**Request Body:**
```json
{
  "text": "Text to convert to speech",
  "cfg_value": 2.0,
  "inference_timesteps": 10,
  "normalize": false,
  "denoise": false,
  "retry_badcase": true
}
```

**Response:** WAV audio file

### `POST /tts/clone`
Clone voice from audio sample.

**Request:** Multipart form data
- `text`: Text to convert to speech
- `prompt_audio`: Audio file for voice cloning
- `prompt_text`: (Optional) Transcript of prompt audio
- `cfg_value`: LM guidance value (default: 2.0)
- `inference_timesteps`: Inference steps (default: 10)
- `denoise`: Enable denoising (default: false)

**Response:** WAV audio file

### `POST /tts/stream`
Generate speech with streaming for low latency.

**Request Body:** Same as `/tts/generate`

**Response:** Streaming WAV audio

### `POST /tts/batch`
Generate speech for multiple texts.

**Request Body:**
```json
{
  "texts": ["First text", "Second text", "Third text"],
  "cfg_value": 2.0,
  "inference_timesteps": 10,
  "normalize": false,
  "denoise": false
}
```

**Response:**
```json
{
  "status": "success",
  "count": 3
}
```

## Configuration

### Environment Variables

Set these in `app.py` or as Modal secrets:

- `MODEL_ID`: HuggingFace model ID (default: `dicksonsarpong9/voxcpm_nigeria_accent`)
- `CACHE_DIR`: Model cache directory (default: `/model_cache`)

### Generation Parameters

- `cfg_value`: LM guidance on LocDiT (0.0-10.0, default: 2.0)
  - Higher values: Better adherence to prompts
  - Lower values: More natural but less controlled
- `inference_timesteps`: LocDiT inference steps (1-50, default: 10)
  - Higher values: Better quality, slower
  - Lower values: Faster, lower quality
- `normalize`: Enable external text normalization
- `denoise`: Enable external denoising (restricts to 16kHz)
- `retry_badcase`: Enable retry mode for difficult cases (max 3 times)

## Testing

### Automated Tests

Run the comprehensive test suite:
```bash
python test_deployment.py <your-service-url>
```

### Accent Testing

Test the Nigerian accent specifically:
```bash
python test_accent.py
```

This will generate 4 test audio files:
1. `accent_test_1.wav`: Name and location introduction
2. `accent_test_2.wav`: General greeting
3. `accent_test_3.wav`: Shopping scenario
4. `accent_test_4.wav`: Accent model introduction

### Manual Testing

Using curl:
```bash
curl -X POST https://your-app.modal.run/tts/generate \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello, this is my Nigerian accent model!"}' \
  --output test.wav
```

## Monitoring & Observability

### Metrics Available

The service exposes Prometheus metrics:

- `voxcpm_requests_total`: Total requests by method and status
- `voxcpm_request_duration_seconds`: Request duration
- `voxcpm_active_requests`: Current active requests
- `voxcpm_audio_duration_seconds`: Generated audio duration
- `voxcpm_generation_time_seconds`: Time to generate audio by type

### Access Metrics

```bash
curl https://voicebreeze--voxcpm-tts-service-fastapi-app.modal.run/metrics
```

Or use the client:
```bash
python client.py metrics
```


### Logging

View logs in Modal dashboard:
```bash
modal app logs voxcpm-tts-service
```

Check if LoRA is loaded correctly:
```bash
python check_lora_loading.py
```

## Directory Structure

```
Finetuned VoxCPM/
├── app.py                      # Modal deployment file
├── client.py                   # CLI client for API interaction
├── requirements.txt            # Python dependencies
├── deploy.sh                   # Linux/Mac deployment script
├── deploy.bat                  # Windows deployment script
├── lora/                       # LoRA files directory
│   ├── lora_config.json        # LoRA configuration
│   └── lora_weights.safetensors # LoRA weights
├── test_api.py                 # Simple API test
├── test_deployment.py          # Comprehensive test suite
├── test_service.py             # Service testing
├── test_accent.py              # Nigerian accent testing
├── setup_lora.py               # LoRA file organization
├── README.md                   # This file
```

## Architecture

```
Client (Python/CLI/HTTP)
    ↓
Modal Load Balancer
    ↓
FastAPI ASGI App
    ↓
VoxCPMModel Class (H100 GPU)
    ↓
VoxCPM with LoRA (Nigerian Accent)
    ↓
Audio Generation
```

## Performance Benchmarks

Approximate performance on H100 GPU:

- **Cold start**: 2-3 minutes (first request after deployment)
- **Warm start**: <1 second (container reuse)
- **Generation speed**: ~10-20x real-time
- **First-byte latency (streaming)**: <500ms
- **Concurrency**: Up to 10 concurrent requests per container

## Cost Optimization

- `scaledown_window=300`: Keep containers warm for 5 minutes
- `timeout=600`: 10-minute maximum request time
- Volume caching: Avoid re-downloading models
- Streaming: Lower memory usage for long texts

**Typical monthly costs (H100 GPU):**
- 1 hour/day: ~$60-100/month
- 4 hours/day: ~$240-400/month
- Always on: ~$1800-3000/month

Use container idle timeout and cold starts to reduce costs.

## Scaling

The deployment automatically scales based on demand:

- **Cold Start**: ~2-3 minutes (first request)
- **Warm Start**: <1 second (container reuse)
- **Horizontal Scaling**: Automatic scaling based on request load
- **GPU Allocation**: One H100 GPU per container

## Troubleshooting

### Deployment Fails
- Check Modal credentials: `modal token new`
- Ensure you have Modal account with GPU access

### Slow First Request
- First request requires model download (~1.67 GB from HuggingFace)
- Subsequent requests are faster due to caching

### Out of Memory
- Reduce `inference_timesteps`
- Use streaming for long texts
- Reduce concurrent requests

### Poor Quality
- Increase `cfg_value` (try 3.0-4.0)
- Increase `inference_timesteps` (try 20-30)
- Ensure `prompt_text` matches `prompt_audio` for cloning

### Accent Not Working
- Check if LoRA is loaded: `python check_lora_loading.py`
- Verify LoRA files are present in `/model_cache`
- Check logs: `modal app logs voxcpm-tts-service`
- Look for "Model loaded with LoRA weights (accent enabled)" message

### "lora_config.json not found"
- Ensure LoRA files are organized in `lora/` directory
- Run `python setup_lora.py` to organize files

## Advanced Usage

### Using Custom Model

If you want to use a different model:

```python
# In app.py, change:
MODEL_ID = os.getenv("MODEL_ID", "your-username/your-model")
```

Deploy with custom model:
```bash
export MODEL_ID="your-username/your-model"
modal deploy app.py
```

### Direct Python Usage

```python
import requests

url = "https://voicebreeze--voxcpm-tts-service-fastapi-app.modal.run/tts/generate"
payload = {
    "text": "Hello from Python!",
    "cfg_value": 2.0,
    "inference_timesteps": 10
}

response = requests.post(url, json=payload)
with open("output.wav", "wb") as f:
    f.write(response.content)
```

## Documentation

- **QUICKSTART.md** - Quick start guide for new users
- **DEPLOY.md** - Detailed deployment instructions
- **LORA_SETUP.md** - LoRA file setup guide
- **QUICK_SETUP.md** - Quick LoRA setup
- **CODE_REVIEW.md** - Code review notes and fixes

## Support

For issues or questions:
- Modal documentation: https://modal.com/docs
- VoxCPM documentation: https://github.com/OpenBMB/VoxCPM
- HuggingFace model: https://huggingface.co/dicksonsarpong9/voxcpm_nigeria_accent
- Open an issue in the repository

## License

This deployment script is provided as-is. The VoxCPM model has its own license.

## Acknowledgments

- VoxCPM model by OpenBMB
- Modal cloud platform
- HuggingFace for model hosting
- Prometheus & Grafana for monitoring