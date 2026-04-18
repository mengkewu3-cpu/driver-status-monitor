"""
Full dataset verification - checks everything in merged_dataset_v2
"""
import os
from collections import defaultdict

DATASET = "autodl_upload/merged_dataset_v2"
CLASSES = ["awake", "distracted", "fatigue", "drinking", "phone", "smoking", "yawn"]
SPLITS = ["train", "valid", "test"]

def get_source(filename):
    if filename.startswith("edrink_"): return "edrink"
    if filename.startswith("roboflow_"): return "roboflow"
    if filename.startswith("distracted_drive"): return "distracted_drive"
    if filename.startswith("driver_behavior"): return "driver_behavior"
    if filename.startswith("driver_distraction"): return "driver_distraction"
    if filename.startswith("drowsiness"): return "drowsiness"
    return "other"

def main():
    print("=" * 70)
    print("FULL DATASET VERIFICATION REPORT")
    print("=" * 70)

    # 1. File counts per split
    print("\n[1] FILE COUNTS PER SPLIT")
    print("-" * 50)
    total_imgs = 0
    total_lbls = 0
    errors = []

    for split in SPLITS:
        img_dir = os.path.join(DATASET, "images", split)
        lbl_dir = os.path.join(DATASET, "labels", split)
        
        imgs = set(os.path.splitext(f)[0] for f in os.listdir(img_dir) if f.endswith(('.jpg','.png','.jpeg')))
        lbls = set(os.path.splitext(f)[0] for f in os.listdir(lbl_dir) if f.endswith('.txt'))
        
        missing_lbl = imgs - lbls
        missing_img = lbls - imgs
        
        print(f"  {split}: images={len(imgs)}, labels={len(lbls)}, missing_label={len(missing_lbl)}, missing_image={len(missing_img)}")
        total_imgs += len(imgs)
        total_lbls += len(lbls)
        
        if missing_lbl:
            errors.append(f"{split}: {len(missing_lbl)} images without labels")
        if missing_img:
            errors.append(f"{split}: {len(missing_img)} labels without images")

    print(f"  TOTAL: images={total_imgs}, labels={total_lbls}")

    # 2. Class instance counts per split
    print("\n[2] CLASS INSTANCES PER SPLIT")
    print("-" * 50)
    
    class_per_split = {}
    for split in SPLITS:
        lbl_dir = os.path.join(DATASET, "labels", split)
        counts = defaultdict(int)
        
        for f in os.listdir(lbl_dir):
            if not f.endswith('.txt'): continue
            with open(os.path.join(lbl_dir, f)) as fh:
                for line in fh:
                    parts = line.strip().split()
                    if len(parts) >= 5:
                        c = int(parts[0])
                        counts[c] += 1
                    elif len(parts) > 0:
                        errors.append(f"BAD FORMAT: {split}/{f}")
        
        class_per_split[split] = counts

    # Print table
    header = f"  {'Class':<12}"
    for s in SPLITS:
        header += f"  {s:>8}"
    header += f"  {'TOTAL':>8}"
    print(header)
    
    grand_total = 0
    for c_id in range(7):
        row = f"  {CLASSES[c_id]:<12}"
        row_total = 0
        for s in SPLITS:
            v = class_per_split[s].get(c_id, 0)
            row += f"  {v:>8}"
            row_total += v
        row += f"  {row_total:>8}"
        print(row)
        grand_total += row_total
    print(f"  {'TOTAL':<12}", end="")
    for s in SPLITS:
        print(f"  {sum(class_per_split[s].values()):>8}", end="")
    print(f"  {grand_total:>8}")

    # 3. Images per source per split
    print("\n[3] IMAGES PER SOURCE PER SPLIT")
    print("-" * 50)
    
    source_per_split = {}
    for split in SPLITS:
        img_dir = os.path.join(DATASET, "images", split)
        counts = defaultdict(int)
        for f in os.listdir(img_dir):
            counts[get_source(f)] += 1
        source_per_split[split] = counts

    all_sources = sorted(set(s for d in source_per_split.values() for s in d))
    header = f"  {'Source':<22}"
    for s in SPLITS:
        header += f"  {s:>8}"
    header += f"  {'TOTAL':>8}"
    print(header)
    
    for src in all_sources:
        row = f"  {src:<22}"
        row_total = 0
        for s in SPLITS:
            v = source_per_split[s].get(src, 0)
            row += f"  {v:>8}"
            row_total += v
        row += f"  {row_total:>8}"
        print(row)

    # 4. Drinking instances per source (the key question)
    print("\n[4] DRINKING (CLASS 3) INSTANCES PER SOURCE")
    print("-" * 50)
    
    drinking_by_source = defaultdict(int)
    drinking_images_by_source = defaultdict(int)
    
    for split in SPLITS:
        lbl_dir = os.path.join(DATASET, "labels", split)
        for f in os.listdir(lbl_dir):
            if not f.endswith('.txt'): continue
            src = get_source(f)
            has_drinking = False
            with open(os.path.join(lbl_dir, f)) as fh:
                for line in fh:
                    parts = line.strip().split()
                    if len(parts) >= 5 and parts[0] == '3':
                        drinking_by_source[src] += 1
                        has_drinking = True
            if has_drinking:
                drinking_images_by_source[src] += 1

    for src in sorted(drinking_by_source, key=lambda x: -drinking_by_source[x]):
        print(f"  {src:<22}  images={drinking_images_by_source[src]:>5}  instances={drinking_by_source[src]:>5}")
    print(f"  {'TOTAL':<22}  images={sum(drinking_images_by_source.values()):>5}  instances={sum(drinking_by_source.values()):>5}")

    # 5. Label format check
    print("\n[5] LABEL FORMAT CHECK")
    print("-" * 50)
    
    bad_format = 0
    bad_class = 0
    bad_bbox = 0
    small_bbox = 0
    
    for split in SPLITS:
        lbl_dir = os.path.join(DATASET, "labels", split)
        for f in os.listdir(lbl_dir):
            if not f.endswith('.txt'): continue
            with open(os.path.join(lbl_dir, f)) as fh:
                for i, line in enumerate(fh):
                    parts = line.strip().split()
                    if len(parts) == 0: continue
                    if len(parts) != 5:
                        bad_format += 1
                        continue
                    try:
                        c = int(parts[0])
                        x, y, w, h = map(float, parts[1:])
                        if c < 0 or c > 6: bad_class += 1
                        if not (0 <= x <= 1 and 0 <= y <= 1 and 0 <= w <= 1 and 0 <= h <= 1): bad_bbox += 1
                        if w < 0.005 or h < 0.005: small_bbox += 1
                    except ValueError:
                        bad_format += 1

    print(f"  Invalid format (!=5 fields): {bad_format}")
    print(f"  Invalid class ID:            {bad_class}")
    print(f"  Out-of-bounds bbox:          {bad_bbox}")
    print(f"  Extremely small bbox:        {small_bbox}")
    
    all_ok = bad_format == 0 and bad_class == 0 and bad_bbox == 0 and small_bbox == 0
    print(f"  STATUS: {'ALL OK' if all_ok else 'ISSUES FOUND'}")

    # 6. Summary
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print(f"  Total images: {total_imgs}")
    print(f"  Total labels: {total_lbls}")
    print(f"  Image-label match: {'OK' if not errors else 'ERRORS'}")
    print(f"  Format check: {'OK' if all_ok else 'ERRORS'}")
    if errors:
        print(f"  Errors:")
        for e in errors:
            print(f"    - {e}")

if __name__ == "__main__":
    main()
