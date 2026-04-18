"""
Fix two issues found in deep label check:
1. Remove 36 yawn labels with y_center < 0.30 (eye region, same bug as previous cleanup)
2. Remove 56 drinking fullscreen bboxes (w>0.95 and h>0.95, lazy annotation)
"""
import os

DATASET = "autodl_upload/merged_dataset_v2"
SPLITS = ["train", "valid", "test"]

yawn_removed = 0
drinking_fullscreen_removed = 0
files_modified = 0

for split in SPLITS:
    lbl_dir = os.path.join(DATASET, "labels", split)
    for f in os.listdir(lbl_dir):
        if not f.endswith('.txt'):
            continue
        
        lbl_path = os.path.join(lbl_dir, f)
        with open(lbl_path, 'r') as fh:
            lines = fh.readlines()
        
        new_lines = []
        modified = False
        
        for line in lines:
            parts = line.strip().split()
            if len(parts) != 5:
                new_lines.append(line)
                continue
            
            c = int(parts[0])
            x, y, w, h = float(parts[1]), float(parts[2]), float(parts[3]), float(parts[4])
            
            # Fix 1: Remove yawn (class 6) with y_center < 0.30
            if c == 6 and y < 0.30:
                yawn_removed += 1
                modified = True
                continue
            
            # Fix 2: Remove drinking (class 3) with fullscreen bbox
            if c == 3 and w > 0.95 and h > 0.95:
                drinking_fullscreen_removed += 1
                modified = True
                continue
            
            new_lines.append(line)
        
        if modified:
            files_modified += 1
            if new_lines:
                with open(lbl_path, 'w') as fh:
                    fh.writelines(new_lines)
            else:
                # If no labels left, keep empty file (image stays, no annotation)
                with open(lbl_path, 'w') as fh:
                    pass

print(f"Yawn eye-region labels removed: {yawn_removed}")
print(f"Drinking fullscreen bbox removed: {drinking_fullscreen_removed}")
print(f"Files modified: {files_modified}")
