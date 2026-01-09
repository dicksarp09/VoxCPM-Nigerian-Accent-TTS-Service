#!/usr/bin/env python3
"""
Simple test script for VoxCPM TTS Service
Run this after deployment to verify everything works.
"""

import requests
import sys
import time
import json

# Update this with your actual service URL
BASE_URL = "https://your-app-name--voxcpm-tts-service.modal.run"


def test_connection():
    """Test if service is reachable"""
    print("\n1. Testing connection...")
    try:
        response = requests.get(f"{BASE_URL}/", timeout=10)
        if response.status_code == 200:
            print("   ✓ Service is reachable")
            return True
        else:
            print(f"   ✗ Unexpected status: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"   ✗ Cannot connect to {BASE_URL}")
        print("   Make sure you've deployed and updated BASE_URL")
        return False
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False


def test_health():
    """Test health endpoint"""
    print("\n2. Testing health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=30)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✓ Status: {data.get('status')}")
            print(f"   ✓ Model: {data.get('model_id')}")
            print(f"   ✓ Sample Rate: {data.get('sample_rate')} Hz")
            return True
        else:
            print(f"   ✗ Status: {response.status_code}")
            print(f"   {response.text}")
            return False
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False


def test_debug():
    """Test debug endpoint to see model files"""
    print("\n3. Testing debug endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/debug/files", timeout=30)
        if response.status_code == 200:
            data = response.json()
            print("   ✓ Debug info retrieved")
            if "files" in data:
                print(f"   Files in cache: {len(data['files'])}")
                if data["files"]:
                    print(f"   First 5 files: {data['files'][:5]}")
            if "error" in data:
                print(f"   Note: {data['error']}")
            return True
        else:
            print(f"   ✗ Status: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False


def test_generate():
    """Test basic text generation"""
    print("\n4. Testing text generation...")
    print("   This may take 1-2 minutes on first request...")
    try:
        payload = {
            "text": "Hello, this is a test of the VoxCPM text-to-speech service.",
            "cfg_value": 2.0,
            "inference_timesteps": 10,
        }

        start_time = time.time()
        response = requests.post(f"{BASE_URL}/tts/generate", json=payload, timeout=300)
        duration = time.time() - start_time

        if response.status_code == 200:
            size = len(response.content)
            print(f"   ✓ Generation successful")
            print(f"   ✓ Generated {size} bytes in {duration:.1f}s")

            # Save to file
            with open("test_output.wav", "wb") as f:
                f.write(response.content)
            print("   ✓ Saved to test_output.wav")
            return True
        else:
            print(f"   ✗ Status: {response.status_code}")
            print(f"   {response.text}")
            return False
    except requests.exceptions.Timeout:
        print("   ✗ Request timed out (may be loading model)")
        print("   Try again in a few minutes")
        return False
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False


def test_streaming():
    """Test streaming generation"""
    print("\n5. Testing streaming generation...")
    try:
        payload = {
            "text": "Streaming generation test with multiple sentences.",
            "cfg_value": 2.0,
            "inference_timesteps": 10,
        }

        start_time = time.time()
        first_chunk_time = None
        total_bytes = 0

        response = requests.post(
            f"{BASE_URL}/tts/stream", json=payload, stream=True, timeout=300
        )

        if response.status_code == 200:
            print("   ✓ Streaming started")
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    total_bytes += len(chunk)
                    if first_chunk_time is None:
                        first_chunk_time = time.time() - start_time
                        print(f"   ✓ First chunk received in {first_chunk_time:.1f}s")

            duration = time.time() - start_time
            print(f"   ✓ Streaming completed in {duration:.1f}s")
            print(f"   ✓ Received {total_bytes} bytes")
            return True
        else:
            print(f"   ✗ Status: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False


def test_metrics():
    """Test metrics endpoint"""
    print("\n6. Testing metrics endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/metrics", timeout=10)
        if response.status_code == 200:
            metrics = response.text
            print(f"   ✓ Metrics retrieved ({len(metrics)} bytes)")

            # Check for key metrics
            if "voxcpm_requests_total" in metrics:
                print("   ✓ Request counter found")
            if "voxcpm_request_duration_seconds" in metrics:
                print("   ✓ Duration histogram found")
            return True
        else:
            print(f"   ✗ Status: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False


def main():
    print("=" * 60)
    print("VoxCPM TTS Service Test Suite")
    print("=" * 60)

    # Check if URL is set
    if "your-app-name" in BASE_URL:
        print("\n⚠ WARNING: Please update BASE_URL in this script")
        print(f"   Current: {BASE_URL}")
        print("   Update with your actual Modal service URL")
        return 1

    # Run tests
    results = []

    results.append(("Connection", test_connection()))
    if results[-1][1]:  # Only continue if connection works
        results.append(("Health Check", test_health()))
        results.append(("Debug Info", test_debug()))
        results.append(("Generate", test_generate()))
        results.append(("Streaming", test_streaming()))
        results.append(("Metrics", test_metrics()))

    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{name:20s}: {status}")

    print(f"\nPassed: {passed}/{total}")

    if passed == total:
        print("\n🎉 All tests passed! Your service is working correctly.")
        return 0
    else:
        print("\n⚠ Some tests failed. Check the errors above.")
        return 1


if __name__ == "__main__":
    # Allow custom URL from command line
    if len(sys.argv) > 1:
        BASE_URL = sys.argv[1]
        print(f"Using custom URL: {BASE_URL}")

    sys.exit(main())
