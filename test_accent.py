#!/usr/bin/env python3
"""
Quick test to verify Nigerian accent is loaded
"""

import requests

BASE_URL = "https://voicebreeze--voxcpm-tts-service-fastapi-app.modal.run"


def test_accent():
    print("Testing Nigerian Accent Model\n" + "=" * 50)

    # Test text that would show accent
    texts = [
        "Hello, my name is Oluwaseun. I come from Lagos, Nigeria.",
        "How are you doing today? Do you like the accent?",
        "I would like to go to the market. I want to buy some fruits.",
        "This is a test of the Nigerian accent model. I want to buy some fruits.",
    ]

    print("\nGenerating speech with Nigerian accent...\n")

    for i, text in enumerate(texts, 1):
        print(f"{i}. Generating: '{text}'")

        try:
            response = requests.post(
                f"{BASE_URL}/tts/generate",
                json={"text": text, "cfg_value": 2.0, "inference_timesteps": 10},
                timeout=300,
            )

            if response.status_code == 200:
                filename = f"accent_test_{i}.wav"
                with open(filename, "wb") as f:
                    f.write(response.content)
                size = len(response.content)
                print(f"   ✓ Saved: {filename} ({size} bytes)")
            else:
                print(f"   ✗ Error: {response.status_code}")

        except Exception as e:
            print(f"   ✗ Failed: {e}")

    print("\n" + "=" * 50)
    print("Test complete!")
    print("Listen to the files to verify Nigerian accent is present.\n")

    # Check debug info
    print("Checking model info...")
    try:
        response = requests.get(f"{BASE_URL}/debug/files", timeout=30)
        if response.status_code == 200:
            data = response.json()
            if "files" in data:
                print(f"\nFiles in model cache:")
                for f in data["files"][:10]:  # Show first 10
                    print(f"  - {f}")
    except Exception as e:
        print(f"Could not get debug info: {e}")


if __name__ == "__main__":
    if "your-app-name" in BASE_URL:
        print(
            "\n⚠ Please update BASE_URL in this script with your actual Modal service URL"
        )
        print(f"Current: {BASE_URL}\n")
    else:
        test_accent()
