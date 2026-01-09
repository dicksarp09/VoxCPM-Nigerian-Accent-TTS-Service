#!/bin/bash
# VoxCPM Modal Deployment Script for Linux/Mac

echo "========================================"
echo "VoxCPM TTS Service Deployment"
echo "========================================"
echo ""

# Check if Modal is installed
if ! python -c "import modal" 2>/dev/null; then
    echo "Installing Modal..."
    pip install modal
fi

# Deploy the application
echo ""
echo "Deploying to Modal..."
modal deploy app.py

if [ $? -ne 0 ]; then
    echo ""
    echo "Deployment failed!"
    exit 1
fi

echo ""
echo "========================================"
echo "Deployment successful!"
echo "========================================"
echo ""
echo "Your service is now running on Modal."
echo ""
echo "To use the service:"
echo "1. Get your app URL from the Modal dashboard"
echo "2. Update BASE_URL in client.py"
echo "3. Run: python client.py health"
echo ""
echo "Example commands:"
echo "  python client.py generate \"Hello world\" -o output.wav"
echo "  python client.py clone \"Hello\" -p voice.wav -o cloned.wav"
echo "  python client.py stream \"Streaming text\" -o output.wav"
echo "  python client.py batch \"Text 1\" \"Text 2\" -o outputs/"
echo "  python client.py health"
echo "  python client.py metrics"
echo ""