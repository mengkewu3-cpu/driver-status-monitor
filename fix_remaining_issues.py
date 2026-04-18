"""
Fix all remaining issues:
1. Data leakage: remove edrink_ duplicates from valid/test that overlap with train
2. Duplicate bboxes: deduplicate bboxes with IoU > 0.9
3. Extreme aspect ratio: remove bboxes with w/h > 8 or h/w > 8
4. Fullscreen bboxes: remove awake/distracted fullscreen bboxes
"""
import os
import hashlib
from collections import defaultdict

DATASET = "autodl_upload/merged_dataset_v2"
SPLITS = ["train", "valid", "test"]
CLASSES = ["awake", "distracted", "fatigue", "drinking", "phone", "smoking", "yawn"]


def fix_data_leakage():
    """Remove leaked images from valid/test that are duplicates of train images"""
    print("\n=== Fix 1: Data Leakage ===")
    
    # Build hash map of ALL train images
    train_dir = os.path.join(DATASET, "images", "train")
    train_hashes = set()
    print("  Hashing all train images...")
    for f in os.listdir(train_dir):
        path = os.path.join(train_dir, f)
        try:
            train_hashes.add(hashlib.md5(open(path, 'rb').read()).hexdigest())
        except:
            pass
    print(f"  Hashed {len(train_hashes)} train images")
    
    # Check valid and test for duplicates
    removed = 0
    for split in ["valid", "test"]:
        img_dir = os.path.join(DATASET, "images", split)
        lbl_dir = os.path.join(DATASET, "labels", split)
        
        for f in os.listdir(img_dir):
            path = os.path.join(img_dir, f)
            try:
                h = hashlib.md5(open(path, 'rb').read()).hexdigest()
            except:
                continue
            
            if h in train_hashes:
                # Remove image and label
                os.remove(path)
                lbl_name = os.path.splitext(f)[0] + ".txt"
                lbl_path = os.path.join(lbl_dir, lbl_name)
                if os.path.exists(lbl_path):
                    os.remove(lbl_path)
                removed += 1
    
    print(f"  Removed {removed} leaked images from valid/test")


def fix_duplicate_bboxes():
    """Remove duplicate bboxes with IoU > 0.9 within same image"""
    print("\n=== Fix 2: Duplicate Bboxes ===")
    
    def iou(b1, b2):
        x1, y1, w1, h1 = b1
        x2, y2, w2, h2 = b2
        l1, r1 = x1-w1/2, x1+w1/2
        t1, bt1 = y1-h1/2, y1+h1/2
        l2, r2 = x2-w2/2, x2+w2/2
        t2, bt2 = y2-h2/2, y2+h2/2
        il = max(l1,l2); ir = min(r1,r2)
        it = max(t1,t2); ib = min(bt1,bt2)
        if ir <= il or ib <= it: return 0
        inter = (ir-il)*(ib-it)
        union = w1*h1 + w2*h2 - inter
        return inter/union if union > 0 else 0
    
    deduped = 0
    for split in SPLITS:
        lbl_dir = os.path.join(DATASET, "labels", split)
        for f in os.listdir(lbl_dir):
            if not f.endswith('.txt'): continue
            lbl_path = os.path.join(lbl_dir, f)
            with open(lbl_path) as fh:
                lines = fh.readlines()
            
            bboxes = []
            for line in lines:
                parts = line.strip().split()
                if len(parts) == 5:
                    c = int(parts[0])
                    coords = tuple(map(float, parts[1:]))
                    bboxes.append((c, coords, line))
            
            # Mark duplicates for removal
            keep = [True] * len(bboxes)
            for i in range(len(bboxes)):
                if not keep[i]: continue
                for j in range(i+1, len(bboxes)):
                    if not keep[j]: continue
                    if bboxes[i][0] == bboxes[j][0] and iou(bboxes[i][1], bboxes[j][1]) > 0.9:
                        keep[j] = False
                        deduped += 1
            
            if not all(keep):
                new_lines = [bboxes[i][2] for i in range(len(bboxes)) if keep[i]]
                with open(lbl_path, 'w') as fh:
                    fh.writelines(new_lines)
    
    print(f"  Removed {deduped} duplicate bboxes")


def fix_extreme_bboxes():
    """Remove bboxes with extreme aspect ratio or fullscreen"""
    print("\n=== Fix 3: Extreme Aspect Ratio + Fullscreen Bboxes ===")
    
    extreme_removed = 0
    fullscreen_removed = 0
    files_modified = 0
    
    for split in SPLITS:
        lbl_dir = os.path.join(DATASET, "labels", split)
        for f in os.listdir(lbl_dir):
            if not f.endswith('.txt'): continue
            lbl_path = os.path.join(lbl_dir, f)
            with open(lbl_path) as fh:
                lines = fh.readlines()
            
            new_lines = []
            modified = False
            for line in lines:
                parts = line.strip().split()
                if len(parts) != 5:
                    new_lines.append(line)
                    continue
                
                c = int(parts[0])
                w, h = float(parts[3]), float(parts[4])
                
                # Remove extreme aspect ratio (> 8:1)
                if h > 0 and w > 0:
                    ratio = max(w/h, h/w)
                    if ratio > 8:
                        extreme_removed += 1
                        modified = True
                        continue
                
                # Remove fullscreen bboxes (w>0.95 and h>0.95) for awake/distracted
                if c in [0, 1] and w > 0.95 and h > 0.95:
                    fullscreen_removed += 1
                    modified = True
                    continue
                
                new_lines.append(line)
            
            if modified:
                files_modified += 1
                with open(lbl_path, 'w') as fh:
                    fh.writelines(new_lines)
    
    print(f"  Extreme aspect ratio removed: {extreme_removed}")
    print(f"  Fullscreen bboxes removed: {fullscreen_removed}")
    print(f"  Files modified: {files_modified}")


if __name__ == "__main__":
    fix_data_leakage()
    fix_duplicate_bboxes()
    fix_extreme_bboxes()
    print("\nAll fixes applied.")
