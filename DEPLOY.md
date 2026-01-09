# Quick Start - VoxCPM Finetuned Model Deployment

Your model is already complete on HuggingFace! No local files needed.

## What Changed

Since your model `dicksonsarpong9/voxcpm_nigeria_accent` contains all files:
- `pytorch_model.bin` (1.3 GB)
- `audiovae.pth` (301 MB)
- `config.json`
- `lora_config.json`
- `lora_weights.safetensors` (55.7 MB)
- Tokenizer files

**You don't need local files!** The entire model downloads from HuggingFace.

## Quick Deploy (3 Steps)

### 1. Just Deploy

```bash
modal deploy app.py
```

That's it! No setup scripts needed.

### 2. Get Your Service URL

After deployment, Modal will show your URL like:
```
https://your-app-name--voxcpm-tts-service.modal.run
```

### 3. Test

```bash
curl -X POST https://your-app.modal.run/tts/generate \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello! This is my Nigerian accent model!"}' \
  --output test.wav
```

## What Happens During Deployment

1. **Build Step** (~2-3 minutes):
   - Downloads VoxCPM package
   - Downloads ZipEnhancer

2. **Model Download** (~3-5 minutes):
   - Downloads your complete model from HuggingFace
   - Model size: ~1.67 GB
   - Files cached in `/model_cache`

3. **Model Loading** (~1-2 minutes):
   - Loads model from `/model_cache`
   - Ready for inference

4. **Inference** (<1 second per request):
   - Text input → Audio output

## API Endpoints

```bash
# Health check
curl https://your-app.modal.run/health

# Generate speech
curl -X POST https://your-app.modal.run/tts/generate \
  -H "Content-Type: application/json" \
  -d '{"text": "Your text here"}' \
  --output output.wav

# Stream generation (lower latency)
curl -X POST https://your-app.modal.run/tts/stream \
  -H "Content-Type: application/json" \
  -d '{"text": "Your text here"}' \
  --output stream.wav

# Batch processing
curl -X POST https://your-app.modal.run/tts/batch \
  -H "Content-Type: application/json" \
  -d '{"texts": ["Text 1", "Text 2", "Text 3"]}'

# Metrics
curl https://your-app.modal.run/metrics
```

## Request Parameters

```json
{
  "text": "Your text to convert to speech",
  "cfg_value": 2.0,           // LM guidance (0.0-10.0)
  "inference_timesteps": 10,   // Quality/Speed (1-50, higher = better quality)
  "normalize": false,           // Text normalization
  "denoise": false,            // Audio denoising
  "retry_badcase": true         // Retry on difficult text
}
```

## Quality vs Speed

**Fastest** (low latency):
```json
{
  "text": "...",
  "inference_timesteps": 5,
  "cfg_value": 1.5
}
```

**Balanced** (default):
```json
{
  "text": "...",
  "inference_timesteps": 10,
  "cfg_value": 2.0
}
```

**Best Quality** (slower):
```json
{
  "text": "...",
  "inference_timesteps": 20,
  "cfg_value": 3.0
}
```

## Monitoring

```bash
# View logs
modal app logs voxcpm-tts-service

# Check metrics
curl https://your-app.modal.run/metrics

# Metrics include:
# - Request count
# - Request duration
# - Active requests
# - Generation time
# - Audio duration
```

## Troubleshooting

**"Connection error"**
- Check service URL is correct
- Ensure deployment completed successfully

**"First request is slow"**
- Expected! First request loads model (~1-2 minutes)
- Subsequent requests are fast (<1 second)

**"Out of memory"**
- Reduce `inference_timesteps`
- Check if H100 GPU is available

**"Poor audio quality"**
- Increase `inference_timesteps` to 15-20
- Increase `cfg_value` to 2.5-3.0

## Cost

- **Build**: Free (once)
- **Model download**: Free (once, cached)
- **H100 GPU**: ~$0.07-0.10/minute
- **Idle time**: Scales down after 5 minutes

**Typical usage**:
- 1 hour/day: ~$60-100/month
- 4 hours/day: ~$240-400/month

## Next Steps

1. Deploy: `modal deploy app.py`
2. Test with curl or test_deployment.py
3. Set up monitoring (docker-compose up)
4. Integrate into your application

## Documentation

- **README.md** - Full API documentation
- **test_deployment.py** - Automated testing
- **docker-compose.yml** - Monitoring stack (Prometheus + Grafana)