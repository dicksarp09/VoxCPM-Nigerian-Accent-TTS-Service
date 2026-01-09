"""
Test script for VoxCPM TTS Service
"""

import requests
import time
import sys

BASE_URL = "https://your-app-name--voxcpm-tts-service.modal.run"


def test_health():
    """Test health endpoint"""
    print("\n1. Testing /health endpoint...")
    url = f"{BASE_URL}/health"
    response = requests.get(url)
    assert response.status_code == 200, f"Health check failed: {response.status_code}"
    data = response.json()
    assert data["status"] == "healthy"
    print("   ✓ Health check passed")
    return data


def test_generate():
    """Test basic text generation"""
    print("\n2. Testing /tts/generate endpoint...")
    url = f"{BASE_URL}/tts/generate"
    payload = {
        "text": "This is a test of the VoxCPM text-to-speech service.",
        "cfg_value": 2.0,
        "inference_timesteps": 10,
        "normalize": False,
        "denoise": False,
        "retry_badcase": True,
    }

    start_time = time.time()
    response = requests.post(url, json=payload)
    duration = time.time() - start_time

    assert response.status_code == 200, f"Generation failed: {response.status_code}"
    assert len(response.content) > 0, "Empty audio data"
    print(f"   ✓ Generation completed in {duration:.2f}s")
    print(f"   ✓ Generated {len(response.content)} bytes of audio")
    return response.content


def test_streaming():
    """Test streaming generation"""
    print("\n3. Testing /tts/stream endpoint...")
    url = f"{BASE_URL}/tts/stream"
    payload = {
        "text": "Streaming generation test with multiple sentences to verify the streaming functionality works correctly.",
        "cfg_value": 2.0,
        "inference_timesteps": 10,
        "normalize": False,
        "denoise": False,
    }

    start_time = time.time()
    response = requests.post(url, json=payload, stream=True)
    duration = time.time() - start_time

    assert response.status_code == 200, f"Streaming failed: {response.status_code}"

    chunks_received = 0
    total_bytes = 0
    for chunk in response.iter_content(chunk_size=8192):
        if chunk:
            chunks_received += 1
            total_bytes += len(chunk)

    stream_duration = time.time() - start_time
    print(f"   ✓ Streaming completed in {stream_duration:.2f}s")
    print(f"   ✓ Received {chunks_received} chunks, {total_bytes} bytes")
    print(f"   ✓ First chunk latency: {duration:.2f}s")


def test_metrics():
    """Test metrics endpoint"""
    print("\n4. Testing /metrics endpoint...")
    url = f"{BASE_URL}/metrics"
    response = requests.get(url)
    assert response.status_code == 200, f"Metrics failed: {response.status_code}"
    metrics = response.text

    # Check for expected metrics
    assert "voxcpm_requests_total" in metrics
    assert "voxcpm_request_duration_seconds" in metrics
    assert "voxcpm_active_requests" in metrics

    print("   ✓ Metrics endpoint working")
    print(f"   ✓ Found {len(metrics)} bytes of metrics")


def test_generate_with_params():
    """Test generation with custom parameters"""
    print("\n5. Testing with custom parameters...")
    url = f"{BASE_URL}/tts/generate"
    payload = {
        "text": "Testing with higher quality settings for better audio output.",
        "cfg_value": 3.0,
        "inference_timesteps": 15,
        "normalize": False,
        "denoise": False,
        "retry_badcase": True,
    }

    start_time = time.time()
    response = requests.post(url, json=payload)
    duration = time.time() - start_time

    assert response.status_code == 200, (
        f"Generation with params failed: {response.status_code}"
    )
    print(f"   ✓ High-quality generation completed in {duration:.2f}s")


def test_long_text():
    """Test with long text"""
    print("\n6. Testing with long text...")
    url = f"{BASE_URL}/tts/generate"
    long_text = """This is a longer text to test the service's ability to handle substantial amounts of content. 
    The VoxCPM model should be able to generate high-quality speech even for longer texts.
    We're testing various scenarios to ensure robustness and reliability of the service."""

    payload = {
        "text": long_text,
        "cfg_value": 2.0,
        "inference_timesteps": 10,
        "normalize": False,
        "denoise": False,
        "retry_badcase": True,
    }

    start_time = time.time()
    response = requests.post(url, json=payload)
    duration = time.time() - start_time

    assert response.status_code == 200, (
        f"Long text generation failed: {response.status_code}"
    )
    print(f"   ✓ Long text generation completed in {duration:.2f}s")


def run_all_tests():
    """Run all tests"""
    print("=" * 60)
    print("VoxCPM TTS Service Test Suite")
    print("=" * 60)

    try:
        test_health()
        time.sleep(1)

        test_generate()
        time.sleep(1)

        test_streaming()
        time.sleep(1)

        test_metrics()
        time.sleep(1)

        test_generate_with_params()
        time.sleep(1)

        test_long_text()

        print("\n" + "=" * 60)
        print("✓ All tests passed!")
        print("=" * 60)
        return 0

    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
        return 1
    except requests.exceptions.ConnectionError:
        print(f"\n✗ Connection error. Is the service running?")
        print(f"  URL: {BASE_URL}")
        print(f"  Update BASE_URL in this script to your service URL")
        return 1
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        return 1


if __name__ == "__main__":
    # Check for custom URL
    if len(sys.argv) > 1:
        BASE_URL = sys.argv[1]
        print(f"Using custom URL: {BASE_URL}")

    sys.exit(run_all_tests())
