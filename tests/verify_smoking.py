"""验证 smoking 标签的真实检测能�?""
import os, sys, glob
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "backend"))

from config import settings
from core.yolo_engine import yolo_engine

model_path = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "backend", settings.model_path
))
yolo_engine.load_model(model_path)

# data.yaml: names: ['awake', 'distracted', 'drowsy', 'head drop', 'phone', 'smoking', 'yawn']
# smoking = class_id 5

dataset_base = r"E:\GraduationProject\datasets\drowsiness_data"

for split in ["valid", "test"]:
    label_dir = os.path.join(dataset_base, split, "labels")
    img_dir = os.path.join(dataset_base, split, "images")
    if not os.path.isdir(label_dir):
        continue
    
    # 找标注中包含 class_id=5 (smoking) 的图�?    smoking_imgs = []
    for lbl in glob.glob(os.path.join(label_dir, "*.txt")):
        with open(lbl, "r") as f:
            for line in f:
                if line.strip().startswith("5 "):
                    basename = os.path.splitext(os.path.basename(lbl))[0]
                    img_path = os.path.join(img_dir, basename + ".jpg")
                    if os.path.exists(img_path):
                        smoking_imgs.append(img_path)
                    break
    
    print(f"\n=== {split}: found {len(smoking_imgs)} images labeled as smoking ===")
    tested = 0
    detected = 0
    for img_path in smoking_imgs[:10]:
        r = yolo_engine.detect(img_path, conf=0.25, iou=0.5)
        smoking_hits = [d for d in r if d["class_name"] == "smoking"]
        any_hits = [(d["class_name"], round(d["confidence"], 3)) for d in r]
        status = "HIT" if smoking_hits else "MISS"
        if smoking_hits:
            detected += 1
        tested += 1
        print(f"  [{status}] {os.path.basename(img_path)}: {any_hits}")
    
    print(f"  Smoking detection rate: {detected}/{tested}")

print("\nDone.")
