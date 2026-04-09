"""用训练集真实图片批量验证模型检测能力"""
import os, sys, glob, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import settings
from core.yolo_engine import yolo_engine

model_path = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), settings.model_path))
yolo_engine.load_model(model_path)

dataset_dir = r"E:\GraduationProject\datasets\drowsiness_data"

# 扫描 train 和 valid 各取20张
for split in ["train", "valid", "test"]:
    img_dir = os.path.join(dataset_dir, "driving_behavior", "images", split)
    if not os.path.isdir(img_dir):
        # 尝试直接 split/images
        img_dir = os.path.join(dataset_dir, split, "images")
    if not os.path.isdir(img_dir):
        print(f"[SKIP] {img_dir} not found")
        continue
    
    imgs = glob.glob(os.path.join(img_dir, "*.jpg")) + glob.glob(os.path.join(img_dir, "*.png"))
    sample = random.sample(imgs, min(20, len(imgs)))
    
    hit_count = 0
    class_hits = {}
    print(f"\n=== {split} ({len(imgs)} total images, testing {len(sample)}) ===")
    for img_path in sample:
        r = yolo_engine.detect(img_path, conf=0.25, iou=0.5)
        if r:
            hit_count += 1
            for d in r:
                cn = d["class_name"]
                class_hits[cn] = class_hits.get(cn, 0) + 1
                print(f"  {os.path.basename(img_path)}: {cn} conf={d['confidence']:.3f}")
    
    print(f"  Hit rate: {hit_count}/{len(sample)}")
    print(f"  Class distribution: {class_hits}")

print("\nDone.")
