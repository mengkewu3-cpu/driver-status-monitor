"""
Filter edrink_ images: keep only driving/in-car scenes
Uses CLIP to score each image against text prompts
"""
import os
import shutil
import clip
import torch
from PIL import Image

device = "cuda" if torch.cuda.is_available() else "cpu"
model, preprocess = clip.load("ViT-B/32", device=device)

# Text prompts: 前两条是"车内"场景，后两条是"非车内"场景
texts = clip.tokenize([
    "a person drinking water inside a car",
    "a driver drinking in a vehicle cabin",
    "a person drinking at home or restaurant or outdoors",
    "a person drinking on the street or beach",
]).to(device)

DATASET = "autodl_upload/merged_dataset_v2"
BACKUP_DIR = "autodl_upload/filtered_edrink_backup"
os.makedirs(BACKUP_DIR, exist_ok=True)

SPLITS = ["train", "valid", "test"]
kept = 0
removed = 0

for split in SPLITS:
    img_dir = os.path.join(DATASET, "images", split)
    lbl_dir = os.path.join(DATASET, "labels", split)

    edrink_imgs = [f for f in os.listdir(img_dir) if f.startswith("edrink_")]

    for i, img_file in enumerate(edrink_imgs):
        img_path = os.path.join(img_dir, img_file)

        try:
            image = preprocess(Image.open(img_path)).unsqueeze(0).to(device)

            with torch.no_grad():
                logits_per_image, _ = model(image, texts)
                probs = logits_per_image.softmax(dim=-1).cpu().numpy()[0]

            # probs[0]+probs[1] = 车内驾驶场景得分
            # probs[2]+probs[3] = 非驾驶场景得分
            car_score = probs[0] + probs[1]

            if car_score < 0.4:  # 得分低于 0.4 判定为非驾驶场景
                # 移到备份目录（不删除）
                shutil.move(img_path, os.path.join(BACKUP_DIR, img_file))
                lbl_file = os.path.splitext(img_file)[0] + ".txt"
                lbl_path = os.path.join(lbl_dir, lbl_file)
                if os.path.exists(lbl_path):
                    shutil.move(lbl_path, os.path.join(BACKUP_DIR, lbl_file))
                removed += 1
            else:
                kept += 1

        except Exception as e:
            print(f"Error: {img_file}: {e}")
            kept += 1

        if (i + 1) % 100 == 0:
            print(f"  {split}: {i+1}/{len(edrink_imgs)} processed, kept={kept}, removed={removed}")

    print(f"{split}: done ({len(edrink_imgs)} images)")

print(f"\nResult: Kept={kept}, Removed={removed}")
print(f"Backup: {BACKUP_DIR}")