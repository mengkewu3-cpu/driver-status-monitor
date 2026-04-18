"""
Visualize sample images with their bounding boxes drawn
"""
import os
import random
from PIL import Image, ImageDraw, ImageFont

random.seed(42)

DATASET = "autodl_upload/merged_dataset_v2"
CLASSES = ["awake", "distracted", "fatigue", "drinking", "phone", "smoking", "yawn"]
COLORS = [(0,200,0), (255,165,0), (128,0,128), (0,100,255), (255,0,0), (255,255,0), (0,255,255)]
OUTPUT_DIR = "sample_visualizations"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# Sample from different sources
samples = {
    "edrink": [],
    "roboflow": [],
    "driver_behavior": [],
    "distracted_drive": [],
}

img_dir = os.path.join(DATASET, "images", "train")
lbl_dir = os.path.join(DATASET, "labels", "train")

for f in os.listdir(img_dir):
    for prefix in samples:
        if f.startswith(prefix + "_") or f.startswith(prefix):
            samples[prefix].append(f)

# Pick 3 random from each source
for prefix in samples:
    picked = random.sample(samples[prefix], min(3, len(samples[prefix])))
    
    for img_file in picked:
        img_path = os.path.join(img_dir, img_file)
        lbl_file = os.path.splitext(img_file)[0] + ".txt"
        lbl_path = os.path.join(lbl_dir, lbl_file)
        
        img = Image.open(img_path)
        draw = ImageDraw.Draw(img)
        w, h = img.size
        
        if os.path.exists(lbl_path):
            with open(lbl_path) as fh:
                for line in fh:
                    parts = line.strip().split()
                    if len(parts) != 5:
                        continue
                    cls = int(parts[0])
                    cx, cy, bw, bh = map(float, parts[1:])
                    
                    # Convert YOLO format to pixel coords
                    x1 = int((cx - bw/2) * w)
                    y1 = int((cy - bh/2) * h)
                    x2 = int((cx + bw/2) * w)
                    y2 = int((cy + bh/2) * h)
                    
                    color = COLORS[cls]
                    draw.rectangle([x1, y1, x2, y2], outline=color, width=3)
                    draw.text((x1+2, y1+2), CLASSES[cls], fill=color)
        
        out_path = os.path.join(OUTPUT_DIR, f"{prefix}_{img_file}")
        img.save(out_path)
        print(f"Saved: {out_path}")

print(f"\nDone! Check {OUTPUT_DIR}/ folder")
