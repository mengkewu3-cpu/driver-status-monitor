"""
Merge Roboflow Eating-Drinking dataset into merged_dataset_v2.
- Only takes class 0 (Drinking), maps to class 3 (project's drinking)
- Skips class 1 (Eating)
- Adds 'edrink_' prefix to avoid filename conflicts
- Splits 80/10/10 into train/valid/test
"""
import os
import shutil
import random

random.seed(42)

# Paths
SRC_IMG_DIR = r"datasets\roboflow_eating_drinking\train\images"
SRC_LBL_DIR = r"datasets\roboflow_eating_drinking\train\labels"
DST_BASE = r"autodl_upload\merged_dataset_v2"

# Class mapping: source class 0 (Drinking) -> target class 3 (drinking)
SRC_CLASS = 0
DST_CLASS = 3
PREFIX = "edrink_"

def main():
    # Find all images that contain Drinking (class 0)
    drinking_files = []
    for lbl_file in os.listdir(SRC_LBL_DIR):
        if not lbl_file.endswith(".txt"):
            continue
        lbl_path = os.path.join(SRC_LBL_DIR, lbl_file)
        with open(lbl_path, "r") as f:
            lines = f.readlines()
        
        has_drinking = any(line.strip().startswith(f"{SRC_CLASS} ") for line in lines)
        if has_drinking:
            drinking_files.append(lbl_file)
    
    print(f"Found {len(drinking_files)} images with Drinking labels")
    
    # Shuffle and split 80/10/10
    random.shuffle(drinking_files)
    n = len(drinking_files)
    train_end = int(n * 0.8)
    valid_end = int(n * 0.9)
    
    splits = {
        "train": drinking_files[:train_end],
        "valid": drinking_files[train_end:valid_end],
        "test": drinking_files[valid_end:]
    }
    
    total_copied = 0
    total_drinking_instances = 0
    
    for split, files in splits.items():
        dst_img_dir = os.path.join(DST_BASE, "images", split)
        dst_lbl_dir = os.path.join(DST_BASE, "labels", split)
        
        for lbl_file in files:
            base_name = os.path.splitext(lbl_file)[0]
            
            # Find corresponding image
            img_file = None
            for ext in [".jpg", ".png", ".jpeg"]:
                candidate = base_name + ext
                if os.path.exists(os.path.join(SRC_IMG_DIR, candidate)):
                    img_file = candidate
                    break
            
            if img_file is None:
                continue
            
            # Read and remap labels (only keep Drinking, map 0 -> 3)
            src_lbl_path = os.path.join(SRC_LBL_DIR, lbl_file)
            with open(src_lbl_path, "r") as f:
                lines = f.readlines()
            
            new_lines = []
            for line in lines:
                parts = line.strip().split()
                if len(parts) >= 5 and int(parts[0]) == SRC_CLASS:
                    parts[0] = str(DST_CLASS)
                    new_lines.append(" ".join(parts) + "\n")
                    total_drinking_instances += 1
            
            if not new_lines:
                continue
            
            # Copy image with prefix
            dst_img_name = PREFIX + img_file
            dst_lbl_name = PREFIX + base_name + ".txt"
            
            shutil.copy2(
                os.path.join(SRC_IMG_DIR, img_file),
                os.path.join(dst_img_dir, dst_img_name)
            )
            
            with open(os.path.join(dst_lbl_dir, dst_lbl_name), "w") as f:
                f.writelines(new_lines)
            
            total_copied += 1
        
        print(f"  {split}: {len(files)} files -> copied to {dst_img_dir}")
    
    print(f"\nDone!")
    print(f"Total images copied: {total_copied}")
    print(f"Total drinking instances: {total_drinking_instances}")
    print(f"Split: train={len(splits['train'])}, valid={len(splits['valid'])}, test={len(splits['test'])}")

if __name__ == "__main__":
    main()
