#!/usr/bin/env python3
"""
Setup script for VoxCPM LoRA deployment
Helps organize your LoRA files and verify setup before deployment
"""

import os
import sys
import shutil
from pathlib import Path


def check_file_exists(filepath, description):
    """Check if a file exists and report"""
    if os.path.exists(filepath):
        size = os.path.getsize(filepath) / (1024 * 1024)  # MB
        print(f"✓ {description}: {filepath} ({size:.2f} MB)")
        return True
    else:
        print(f"✗ {description}: {filepath} NOT FOUND")
        return False


def check_lora_config(filepath):
    """Check if lora_config.json is valid"""
    try:
        import json

        with open(filepath) as f:
            config = json.load(f)

        if "lora_config" not in config:
            print(f"✗ lora_config.json missing 'lora_config' key")
            return False

        print(f"✓ lora_config.json structure valid")
        print(f"  - Found keys: {list(config.keys())}")

        required_keys = ["r", "lora_alpha", "target_modules"]
        lora_config = config["lora_config"]
        missing_keys = [k for k in required_keys if k not in lora_config]

        if missing_keys:
            print(f"  ⚠ Warning: Missing recommended keys: {missing_keys}")

        return True
    except json.JSONDecodeError as e:
        print(f"✗ lora_config.json is not valid JSON: {e}")
        return False
    except Exception as e:
        print(f"✗ Error reading lora_config.json: {e}")
        return False


def organize_files():
    """Organize LoRA files into lora/ directory"""
    print("\n" + "=" * 60)
    print("Organizing LoRA Files")
    print("=" * 60 + "\n")

    # Find LoRA files in current directory
    lora_config = None
    lora_weights = None

    for file in os.listdir("."):
        if file == "lora_config.json":
            lora_config = file
        elif file == "lora_weights.safetensors" or "lora_weights" in file:
            lora_weights = file

    # Check if files already in lora/ directory
    lora_dir = Path("lora")
    if lora_dir.exists():
        print("lora/ directory already exists")
        print("Files in lora/:", os.listdir("lora"))

        has_config = (lora_dir / "lora_config.json").exists()
        has_weights = list(lora_dir.glob("*weights*.safetensors"))

        if has_config and has_weights:
            print("\n✓ LoRA files already organized in lora/")
            return True

    # Create lora/ directory
    if not lora_dir.exists():
        print("Creating lora/ directory...")
        lora_dir.mkdir()
        print("✓ Created lora/")

    # Move files if found
    moved_files = False
    if lora_config:
        dest = lora_dir / lora_config
        if not dest.exists():
            print(f"Moving {lora_config} to lora/")
            shutil.move(lora_config, dest)
            moved_files = True

    if lora_weights:
        # Handle various naming conventions
        dest_name = "lora_weights.safetensors"
        dest = lora_dir / dest_name
        if not dest.exists():
            print(f"Moving {lora_weights} to lora/{dest_name}")
            shutil.move(lora_weights, dest)
            moved_files = True

    if moved_files:
        print("\n✓ Files organized")
    else:
        print("\n✓ No files needed moving")

    return True


def main():
    print("=" * 60)
    print("VoxCPM LoRA Setup Verification")
    print("=" * 60 + "\n")

    # Step 1: Organize files
    organize_files()

    # Step 2: Check required files
    print("\n" + "=" * 60)
    print("Checking Required Files")
    print("=" * 60 + "\n")

    lora_dir = "lora"
    config_ok = check_file_exists(
        os.path.join(lora_dir, "lora_config.json"), "LoRA Config"
    )

    weights_path = os.path.join(lora_dir, "lora_weights.safetensors")
    if not os.path.exists(weights_path):
        # Check for alternative names
        alt_weights = []
        if os.path.exists(lora_dir):
            for f in os.listdir(lora_dir):
                if "weights" in f and f.endswith(".safetensors"):
                    alt_weights.append(f)

        if alt_weights:
            print(f"⚠ LoRA Weights found: {alt_weights[0]} (not standard name)")
            print("  Consider renaming to 'lora_weights.safetensors'")
            weights_ok = True
        else:
            weights_ok = check_file_exists(weights_path, "LoRA Weights")
    else:
        weights_ok = check_file_exists(weights_path, "LoRA Weights")

    app_ok = check_file_exists("app.py", "Modal App")
    req_ok = check_file_exists("requirements.txt", "Requirements")

    # Step 3: Validate config
    print("\n" + "=" * 60)
    print("Validating Configuration")
    print("=" * 60 + "\n")

    if config_ok:
        check_lora_config(os.path.join(lora_dir, "lora_config.json"))

    # Step 4: Summary
    print("\n" + "=" * 60)
    print("Setup Summary")
    print("=" * 60 + "\n")

    all_ok = all([config_ok, weights_ok, app_ok, req_ok])

    if all_ok:
        print("✓ All checks passed!")
        print("\nYou're ready to deploy:")
        print("  1. Run: modal deploy app.py")
        print("  2. Test with: python test_deployment.py")
        print("\nOr for deployment with custom model:")
        print("  export MODEL_ID='your-username/your-model'")
        print("  modal deploy app.py")
        return 0
    else:
        print("✗ Some checks failed. Please fix the issues above.")
        print("\nRequired structure:")
        print("  Finetuned VoxCPM/")
        print("  ├── app.py")
        print("  ├── lora/")
        print("  │   ├── lora_config.json")
        print("  │   └── lora_weights.safetensors")
        print("  └── requirements.txt")
        return 1


if __name__ == "__main__":
    sys.exit(main())
