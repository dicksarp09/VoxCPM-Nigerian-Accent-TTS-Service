# Code Review & Fixes for VoxCPM Modal Deployment

## Issues Found and Fixed

### 1. **Hardcoded Finetuned Model ID** (Line 27)
**Problem:**
```python
MODEL_ID = os.getenv("MODEL_ID", "dicksonsarpong9/voxcpm_nigeria_accent")
```
This model ID may not exist publicly on HuggingFace, or may require authentication.

**Fix:**
```python
MODEL_ID = os.getenv("MODEL_ID", "openbmb/VoxCPM1.5")
USE_LORA = os.getenv("USE_LORA", "false").lower() == "true"
```
- Default to the official VoxCPM1.5 model
- Added `USE_LORA` flag to explicitly enable LoRA loading

### 2. **Unconditional LoRA Config Detection** (Lines 109-125)
**Problem:**
The code always checked for `lora_config.json` and tried to load as LoRA without a flag.

**Fix:**
- Added `USE_LORA` environment variable
- Only attempts LoRA loading when explicitly enabled
- Gracefully falls back to standard loading if LoRA config not found

### 3. **Base Model Download** (Line 74)
**Problem:**
Always downloaded base model even when using standard VoxCPM1.5.

**Fix:**
- Removed redundant base model download
- Simplified download commands

### 4. **Model Loading Error Handling**
**Added:**
- Better error messages
- Graceful fallback when LoRA config is missing
- Clear logging about loading mode

## How to Use

### Option 1: Use Official VoxCPM1.5 (Default)
Simply deploy without any environment variables:
```bash
modal deploy app.py
```

### Option 2: Use Your Finetuned Model with LoRA
If you have a LoRA-finetuned model with `lora_config.json`:

```bash
modal deploy app.py --env MODEL_ID=your-username/your-model --env USE_LORA=true
```

Or set environment variables before deployment:
```bash
export MODEL_ID="your-username/your-model"
export USE_LORA="true"
modal deploy app.py
```

### Option 3: Use Your Finetuned Model (Standard)
If you have a fully finetuned model (not LoRA):

```bash
modal deploy app.py --env MODEL_ID=your-username/your-model
```

## Required Model Structure

### For LoRA Models
Your model should have:
```
/model_cache/
├── lora_config.json          # Required for LoRA loading
├── adapter_model.safetensors # LoRA weights
├── config.json
└── ... (other model files)
```

`lora_config.json` format:
```json
{
  "base_model": "openbmb/VoxCPM1.5",
  "lora_config": {
    "r": 16,
    "lora_alpha": 32,
    "target_modules": ["q_proj", "v_proj"],
    ...
  }
}
```

### For Standard Fine-tuned Models
Your model should have:
```
/model_cache/
├── config.json
├── model.safetensors
└── ... (other model files)
```

## Testing Your Deployment

### 1. Health Check
```bash
curl https://your-app--voxcpm-tts-service.modal.run/health
```

### 2. Generate Speech
```bash
curl -X POST https://your-app--voxcpm-tts-service.modal.run/tts/generate \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello, VoxCPM!"}' \
  --output output.wav
```

### 3. Debug Files
```bash
curl https://your-app--voxcpm-tts-service.modal.run/debug/files
```
This shows what files are in the model cache and available model methods.

## Troubleshooting

### Issue: "Model not found" or "404"
**Solution:** Check your MODEL_ID is correct and publicly accessible on HuggingFace Hub.

### Issue: "lora_config.json not found"
**Solution:**
- If using LoRA: Ensure your model has `lora_config.json`
- If not using LoRA: Set `USE_LORA=false` or don't set it

### Issue: "LoRA config loading failed"
**Solution:** Check your `lora_config.json` format matches VoxCPM's LoRAConfig schema.

### Issue: "Out of memory"
**Solution:**
- Reduce `inference_timesteps` in your requests
- Check if H100 GPU is available in your Modal account

### Issue: Slow cold start
**Solution:**
- First request downloads model (~3GB), takes 2-3 minutes
- Subsequent requests are faster (<1 second with cached model)

## Configuration Options

### Environment Variables
- `MODEL_ID`: HuggingFace model ID (default: `openbmb/VoxCPM1.5`)
- `USE_LORA`: Enable LoRA loading (default: `false`)

### Request Parameters
- `cfg_value`: LM guidance (0.0-10.0, default: 2.0)
- `inference_timesteps`: Inference steps (1-50, default: 10)
- `normalize`: Enable text normalization (default: false)
- `denoise`: Enable denoising (default: false)
- `retry_badcase`: Retry on bad cases (default: true)

## Architecture

```
Client Request
    ↓
FastAPI ASGI App (lightweight, no GPU)
    ↓
VoxCPMModel Class (H100 GPU)
    ↓
VoxCPM.generate() / generate_streaming()
    ↓
Audio Response
```

## Cost Optimization

- `min_containers=1`: Keeps one container warm
- `scaledown_window=300`: Scales down after 5 minutes idle
- Consider lowering `inference_timesteps` for faster/cheaper generation

## Next Steps

1. Deploy with default settings first to verify setup
2. Test with official VoxCPM1.5 model
3. Once working, switch to your finetuned model
4. Monitor performance and adjust parameters as needed
5. Set up monitoring with Prometheus/Grafana