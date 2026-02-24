#!/usr/bin/env python3
"""
Quick test training script
"""
import os
import sys
from pathlib import Path

print("🚀 Quick Training Script Started")
print(f"Arguments: {sys.argv}")

if len(sys.argv) != 2:
    print("Usage: python quick_train.py <documents_directory>")
    sys.exit(1)

documents_dir = sys.argv[1]
data_path = Path(documents_dir)

print(f"📁 Checking directory: {data_path}")
print(f"Directory exists: {data_path.exists()}")

if data_path.exists():
    files = list(data_path.glob("*"))
    print(f"Files found: {len(files)}")
    
    for file in files[:5]:  # Show first 5 files
        print(f"  - {file.name} ({file.suffix})")
    
    print("✅ Directory scan complete!")
else:
    print("❌ Directory not found!")

print("🏁 Script finished")
