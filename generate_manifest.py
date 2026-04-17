#!/usr/bin/env python3
"""扫描 images/ 目录生成 manifest.json"""
import os, json

IMAGE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'images')
EXTS = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}

files = sorted([
    f for f in os.listdir(IMAGE_DIR)
    if os.path.splitext(f)[1].lower() in EXTS and f != 'manifest.json'
])

out = os.path.join(IMAGE_DIR, 'manifest.json')
with open(out, 'w') as f:
    json.dump(files, f, indent=2, ensure_ascii=False)

print(f"✅ manifest.json 已生成 ({len(files)} 张图片)")
