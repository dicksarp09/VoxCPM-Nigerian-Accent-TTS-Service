# Quick Start Guide - VoxCPM TTS Service

## Prerequisites

1. **Modal Account**: Sign up at https://modal.com
2. **Modal CLI**: Install and authenticate
   ```bash
   pip install modal
   modal token new
   ```

## Deployment Steps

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

### 3. Get Your Service URL

After deployment, Modal will output your service URL. It looks like:
```
https://your-app-name--voxcpm-tts-service.modal.run
```

### 4. Update Client Configuration

Edit `client.py` and update `BASE_URL` with your service URL:

```python
BASE_URL = "https://your-app-name--voxcpm-tts-service.modal.run"
```

### 5. Test the Service

```bash
# Check health
python client.py health

# Generate speech
python client.py generate "Hello, VoxCPM!" -o output.wav
```

## Usage Examples

### Basic Text-to-Speech

```bash
python client.py generate "This is a test." -o output.wav
```

### High Quality (Slower)

```bash
python client.py generate "High quality speech." -o output.wav \
  --cfg-value 3.0 \
  --timesteps 20
```

### Voice Cloning

```bash
python client.py clone "Hello, this is my voice" \
  -p my_voice.wav \
  -o cloned.wav \
  --prompt-text "Hello, this is my voice"
```

### Streaming (Low Latency)

```bash
python client.py stream "Stream this text" -o output.wav
```

### Batch Processing

```bash
python client.py batch "Text 1" "Text 2" "Text 3" -o outputs/
```

## Monitoring

### View Metrics

```bash
python client.py metrics
```

### Set up Prometheus & Grafana

```bash
# Start monitoring stack
docker-compose up -d

# Access Grafana at http://localhost:3000
# (Default credentials: admin/admin)

# Import the dashboard from grafana-dashboard.json
```

## API Documentation

Your service has built-in API documentation. Open in browser:
```
https://your-app-name--voxcpm-tts-service.modal.run/docs
```

## Troubleshooting

### "Connection error"
- Check your Modal deployment status: `modal app list`
- Verify the service URL is correct

### "Deployment failed"
- Check Modal account has GPU access
- Ensure you have sufficient quota
- Review logs: `modal app logs voxcpm-tts-service`

### Slow first request
- First request requires model download (~3GB)
- Subsequent requests are faster (model cached)
- Consider keeping container warm for frequent use

### Poor audio quality
- Increase `--cfg-value` (try 3.0-4.0)
- Increase `--timesteps` (try 20-30)
- For voice cloning, ensure `--prompt-text` matches the audio

## Cost Optimization Tips

1. **Use container idle timeout**: Keep containers warm during peak hours
2. **Lower timesteps**: Use 10-15 for faster, cheaper generation
3. **Batch requests**: Process multiple texts together
4. **Monitor usage**: Track costs in Modal dashboard

## Next Steps

- **Custom Model**: Modify `MODEL_ID` in `app.py` to use your finetuned model
- **Scaling**: Adjust `allow_concurrent_inputs` for higher throughput
- **Monitoring**: Set up alerts in Prometheus for proactive monitoring
- **Integration**: Use the HTTP API directly in your applications

## Support

- Modal Docs: https://modal.com/docs
- VoxCPM Docs: Check HuggingFace model card
- Issues: Open an issue in the repository