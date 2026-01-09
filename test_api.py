import requests

# Test the VoxCPM TTS API
API_URL = "https://voicebreeze--voxcpm-tts-service-fastapi-app.modal.run"

# Test health endpoint
print("Testing health endpoint...")
health = requests.get(f"{API_URL}/health")
print(f"Health: {health.json()}")

# Test TTS generation
print("\nGenerating speech...")
response = requests.post(
    f"{API_URL}/tts/generate",
    json={"text": "Hello, this is a test of the VoxCPM text to speech model finetuned by Dickson."}
)

if response.status_code == 200:
    with open("audio.wav", "wb") as f:
        f.write(response.content)
    print(f"Success! Audio saved to audio.wav ({len(response.content)} bytes)")
else:
    print(f"Error {response.status_code}: {response.text}")
