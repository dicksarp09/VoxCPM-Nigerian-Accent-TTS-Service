#!/usr/bin/env python3
"""
Check if LoRA is loaded from service logs
"""

import subprocess
import sys


def check_logs():
    print("Checking Modal service logs for LoRA loading...\n")

    # Get recent logs
    try:
        result = subprocess.run(
            ["modal", "app", "logs", "voxcpm-tts-service", "--lines", "50"],
            capture_output=True,
            text=True,
            timeout=30,
        )

        logs = result.stdout

        # Check for LoRA loading messages
        if "Model loaded with LoRA weights (accent enabled)" in logs:
            print("✓ SUCCESS: LoRA weights loaded with accent enabled!\n")
            return True
        elif "LoRA files not found, loading base model only" in logs:
            print("✗ ERROR: LoRA files not found, base model loaded (no accent)\n")
            return False
        elif "LoRA config:" in logs:
            print("✓ LoRA config found and being loaded\n")
            return True
        else:
            print("⚠ Could not determine LoRA loading status from logs\n")
            print("Recent logs:")
            print(logs[-500:] if len(logs) > 500 else logs)
            return None

    except subprocess.TimeoutExpired:
        print("✗ Timeout getting logs\n")
        return None
    except FileNotFoundError:
        print("✗ Modal CLI not found. Please install: pip install modal\n")
        return None
    except Exception as e:
        print(f"✗ Error: {e}\n")
        return None


if __name__ == "__main__":
    result = check_logs()

    if result is False:
        print("\nIf accent is not working, the LoRA files are not being loaded.")
        print("Please check the app.py _load_model() method.")
    elif result is True:
        print("If accent is still not present despite LoRA being loaded,")
        print("the issue may be with the LoRA weights or training quality.")
    else:
        print("Please manually check logs:")
        print("  modal app logs voxcpm-tts-service")
