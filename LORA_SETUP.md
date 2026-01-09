# VoxCPM LoRA Setup Guide

This guide shows how to set up your finetuned VoxCPM model with LoRA weights for deployment on Modal.

## Directory Structure

Create the following directory structure in your project:

```
Finetuned VoxCPM/
├── app.py                    # Modal deployment file
├── lora/                     # LoRA files directory
│   ├── lora_config.json      # Your LoRA configuration
│   └── lora_weights.safetensors  # Your LoRA weights
└── requirements.txt
```

## Your Files

You should have these files from your finetuning:

1. **lora_config.json** - LoRA configuration file
2. **lora_weights.safetensors** - LoRA weights file

## How app.py Works

The deployment uses this exact loading pattern (matching your code):

```python
from voxcpm import VoxCPM
from voxcpm.model.voxcpm import LoRAConfig
import json

# Load LoRA config
with open('/model_cache/lora_config.json') as f:
    lora_info = json.load(f)

# Create LoRA config object
lora_cfg = LoRAConfig(**lora_info['lora_config'])

# Load model with LoRA weights
model = VoxCPM.from_pretrained(
    hf_model_id='dicksonsarpong9/voxcpm_nigeria_accent',  # Base model from HF
    lora_config=lora_cfg,
    lora_weights_path='/model_cache/lora_weights.safetensors'  # Local weights
)

# Generate audio
audio = model.generate(text='Hello!')
```

## Setup Steps

### 1. Organize Your Files

Move your LoRA files to the `lora/` directory:

```bash
mkdir lora
mv lora_config.json lora/
mv lora_weights.safetensors lora/
```

### 2. Verify Directory Structure

```bash
ls -la lora/
# Should show:
# lora_config.json
# lora_weights.safetensors
```

### 3. Update app.py (Optional)

If you want to use a different HuggingFace model ID, set the environment variable:

```bash
export MODEL_ID="your-username/your-model"
modal deploy app.py
```

Or edit line 27 in app.py:
```python
MODEL_ID = os.getenv("MODEL_ID", "your-username/your-model")
```

### 4. Deploy

```bash
modal deploy app.py
```

## What Happens During Deployment

1. **Image Build**:
   - Downloads VoxCPM package
   - Copies your local `lora/` files to `/lora_files` in the image
   - Copies LoRA files from `/lora_files` to `/model_cache`
   - Downloads ZipEnhancer for audio processing

2. **Model Loading** (on first request):
   - Reads `lora_config.json` from `/model_cache`
   - Loads base model from HuggingFace: `dicksonsarpong9/voxcpm_nigeria_accent`
   - Applies LoRA weights from `/model_cache/lora_weights.safetensors`

3. **Inference**:
   - Text input → VoxCPM.generate() → Audio output

## Testing

After deployment, test your service:

### Health Check
```bash
curl https://your-app--voxcpm-tts-service.modal.run/health
```

### Generate Speech
```bash
curl -X POST https://your-app--voxcpm-tts-service.modal.run/tts/generate \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello, this is my Nigerian accent model!"}' \
  --output test.wav
```

### Check Debug Info
```bash
curl https://your-app--voxcpm-tts-service.modal.run/debug/files
```

## Troubleshooting

### Issue: "lora_config.json not found"
**Solution**: Make sure you have:
- Created `lora/` directory
- Moved `lora_config.json` into it
- File name is exactly `lora_config.json` (case-sensitive)

### Issue: "lora_weights.safetensors not found"
**Solution**: Same as above, ensure:
- `lora_weights.safetensors` is in `lora/` directory
- File name is exactly `lora_weights.safetensors` (case-sensitive)

### Issue: "Base model not found"
**Solution**:
- Check `dicksonsarpong9/voxcpm_nigeria_accent` exists on HuggingFace
- Model must be public or you need HF_TOKEN set
- Set `export HF_TOKEN=your_token` if model is private

### Issue: "LoRA config loading failed"
**Solution**: Check `lora_config.json` format:
```json
{
  "lora_config": {
    "r": 16,
    "lora_alpha": 32,
    "target_modules": ["q_proj", "v_proj"],
    ...
  }
}
```

### Issue: "Deployment takes too long"
**Solution**: 
- First deployment downloads VoxCPM package (~2-3 minutes)
- Subsequent deployments are faster (cached)
- Model loading happens on first request (~1-2 minutes)

## Environment Variables

You can set these before deployment:

```bash
# Use different base model
export MODEL_ID="your-username/your-model"

# Deploy
modal deploy app.py
```

## Monitoring

View logs:
```bash
modal app logs voxcpm-tts-service
```

Check metrics:
```bash
curl https://your-app--voxcpm-tts-service.modal.run/metrics
```

## Cost Optimization

- `scaledown_window=300`: Container scales down after 5 minutes idle
- First request cold start: ~2-3 minutes
- Warm requests: <1 second
- Consider keeping container warm during peak hours

## Next Steps

1. ✅ Organize your LoRA files in `lora/` directory
2. ✅ Verify directory structure
3. ✅ Deploy with `modal deploy app.py`
4. ✅ Test with `python test_deployment.py`
5. ✅ Monitor performance and adjust parameters

## Support

- VoxCPM Docs: https://github.com/OpenBMB/VoxCPM
- Modal Docs: https://modal.com/docs
- HuggingFace: https://huggingface.co/dicksonsarpong9/voxcpm_nigeria_accent