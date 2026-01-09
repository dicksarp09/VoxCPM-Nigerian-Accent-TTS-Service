# Quick Setup - VoxCPM LoRA Deployment

## What You Need

Your finetuned VoxCPM model files:
- `lora_config.json`
- `lora_weights.safetensors`

## Quick Setup (3 Steps)

### Step 1: Run Setup Script

```bash
python setup_lora.py
```

This will:
- Create `lora/` directory
- Move your LoRA files into it
- Verify everything is correct

### Step 2: Deploy

```bash
modal deploy app.py
```

### Step 3: Test

```bash
python test_deployment.py
```

## Directory Structure (After Setup)

```
Finetuned VoxCPM/
├── app.py                    # ✓ Deployed
├── lora/                     # ✓ Created by setup_lora.py
│   ├── lora_config.json      # ← Your file (moved here)
│   └── lora_weights.safetensors  # ← Your file (moved here)
├── requirements.txt           # ✓ Required
├── setup_lora.py            # ✓ Setup script
└── test_deployment.py       # ✓ Test script
```

## What app.py Does

```python
# Loads base model from HuggingFace
model = VoxCPM.from_pretrained(
    hf_model_id='dicksonsarpong9/voxcpm_nigeria_accent',
    lora_config=lora_cfg,
    lora_weights_path='/model_cache/lora_weights.safetensors'
)

# Your local LoRA weights are baked into the Modal image
# Base model is downloaded from HuggingFace during image build

audio = model.generate(text='Hello!')
```

## Use Different Model (Optional)

```bash
export MODEL_ID="your-username/your-model"
modal deploy app.py
```

## Troubleshooting

**"lora_config.json not found"**
```bash
python setup_lora.py  # This fixes it
```

**"lora_weights.safetensors not found"**
```bash
python setup_lora.py  # This fixes it
```

**Deployment fails**
```bash
# Check file structure
ls -la lora/

# Should see:
# lora_config.json
# lora_weights.safetensors
```

## Testing Your Service

After deployment, update `BASE_URL` in `test_deployment.py` and run:

```bash
python test_deployment.py
```

## API Usage

```bash
# Generate speech
curl -X POST https://your-app.modal.run/tts/generate \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello, VoxCPM!"}' \
  --output output.wav
```

## Documentation

- **LORA_SETUP.md** - Detailed setup guide
- **README.md** - Full API documentation
- **CODE_REVIEW.md** - Code review and fixes