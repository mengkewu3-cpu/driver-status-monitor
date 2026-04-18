"""
Deep label quality check - goes beyond format to find actual labeling errors
Checks:
1. Duplicate images (identical filenames with different prefixes)
2. Class-specific bbox anomalies (position, size)
3. Images with too many/few labels
4. Corrupted/unreadable images
5. edrink_ data quality spot-check
6. Class co-occurrence analysis (suspicious class combinations)
"""
import os
import hashlib
from collections import defaultdict

DATASET = "autodl_upload/merged_dataset_v2"
CLASSES = ["awake", "distracted", "fatigue", "drinking", "phone", "smoking", "yawn"]
SPLITS = ["train", "valid", "test"]


def check_duplicates():
    """Check for duplicate images by MD5 hash"""
    print("\n[1] DUPLICATE IMAGE CHECK (by MD5 hash, sampling train/500)")
    print("-" * 60)
    
    img_dir = os.path.join(DATASET, "images", "train")
    all_imgs = os.listdir(img_dir)
    
    # Sample 2000 for speed
    import random
    random.seed(42)
    sample = random.sample(all_imgs, min(2000, len(all_imgs)))
    
    hashes = {}
    dupes = []
    for f in sample:
        path = os.path.join(img_dir, f)
        try:
            h = hashlib.md5(open(path, 'rb').read()).hexdigest()
            if h in hashes:
                dupes.append((f, hashes[h]))
            else:
                hashes[h] = f
        except:
            pass
    
    if dupes:
        print(f"  FOUND {len(dupes)} duplicate pairs (sample of 2000):")
        for a, b in dupes[:10]:
            print(f"    {a}  <->  {b}")
    else:
        print(f"  No duplicates found in 2000 sampled images. OK")


def check_bbox_position_by_class():
    """Check if bbox center positions make sense for each class"""
    print("\n[2] BBOX POSITION ANALYSIS BY CLASS")
    print("-" * 60)
    
    # For each class, collect y_center distribution
    # yawn should be in lower half of face (y > 0.4)
    # drinking bbox center should vary
    class_positions = defaultdict(lambda: {"x": [], "y": [], "w": [], "h": []})
    
    for split in SPLITS:
        lbl_dir = os.path.join(DATASET, "labels", split)
        for f in os.listdir(lbl_dir):
            if not f.endswith('.txt'): continue
            with open(os.path.join(lbl_dir, f)) as fh:
                for line in fh:
                    parts = line.strip().split()
                    if len(parts) != 5: continue
                    c = int(parts[0])
                    x, y, w, h = map(float, parts[1:])
                    class_positions[c]["x"].append(x)
                    class_positions[c]["y"].append(y)
                    class_positions[c]["w"].append(w)
                    class_positions[c]["h"].append(h)
    
    print(f"  {'Class':<12} {'Count':>7} {'x_center':>10} {'y_center':>10} {'avg_w':>8} {'avg_h':>8} {'Flags'}")
    for c in range(7):
        d = class_positions[c]
        n = len(d["x"])
        if n == 0: continue
        avg_x = sum(d["x"]) / n
        avg_y = sum(d["y"]) / n
        avg_w = sum(d["w"]) / n
        avg_h = sum(d["h"]) / n
        
        flags = []
        # Check yawn: should NOT be in top of image
        if c == 6:  # yawn
            top_yawns = sum(1 for y in d["y"] if y < 0.3)
            if top_yawns > 0:
                flags.append(f"{top_yawns} yawn with y<0.3")
        
        # Check for full-image bboxes (w>0.95 and h>0.95)
        fullscreen = sum(1 for i in range(n) if d["w"][i] > 0.95 and d["h"][i] > 0.95)
        if fullscreen > 0:
            flags.append(f"{fullscreen} fullscreen bbox")
        
        flag_str = " | ".join(flags) if flags else "OK"
        print(f"  {CLASSES[c]:<12} {n:>7} {avg_x:>10.4f} {avg_y:>10.4f} {avg_w:>8.4f} {avg_h:>8.4f} {flag_str}")


def check_label_count_anomalies():
    """Find images with suspicious number of labels"""
    print("\n[3] LABEL COUNT ANOMALIES (images with >10 or 0 labels)")
    print("-" * 60)
    
    too_many = []
    empty = []
    
    for split in SPLITS:
        lbl_dir = os.path.join(DATASET, "labels", split)
        for f in os.listdir(lbl_dir):
            if not f.endswith('.txt'): continue
            with open(os.path.join(lbl_dir, f)) as fh:
                lines = [l for l in fh.readlines() if l.strip()]
            
            if len(lines) > 10:
                too_many.append((f"{split}/{f}", len(lines)))
            if len(lines) == 0:
                empty.append(f"{split}/{f}")
    
    print(f"  Empty label files: {len(empty)}")
    if empty:
        for e in empty[:5]:
            print(f"    {e}")
    
    print(f"  Files with >10 labels: {len(too_many)}")
    if too_many:
        for f, n in sorted(too_many, key=lambda x: -x[1])[:5]:
            print(f"    {f}: {n} labels")


def check_class_cooccurrence():
    """Check suspicious class combinations in single images"""
    print("\n[4] CLASS CO-OCCURRENCE (suspicious combinations)")
    print("-" * 60)
    
    suspicious = {
        "drinking+smoking": 0,
        "drinking+phone": 0,
        "smoking+phone": 0,
        "yawn+drinking": 0,
        "yawn+smoking": 0,
    }
    suspicious_files = defaultdict(list)
    
    for split in SPLITS:
        lbl_dir = os.path.join(DATASET, "labels", split)
        for f in os.listdir(lbl_dir):
            if not f.endswith('.txt'): continue
            with open(os.path.join(lbl_dir, f)) as fh:
                classes_in_file = set()
                for line in fh:
                    parts = line.strip().split()
                    if len(parts) >= 5:
                        classes_in_file.add(int(parts[0]))
            
            # Check suspicious combos
            if 3 in classes_in_file and 5 in classes_in_file:
                suspicious["drinking+smoking"] += 1
                suspicious_files["drinking+smoking"].append(f"{split}/{f}")
            if 3 in classes_in_file and 4 in classes_in_file:
                suspicious["drinking+phone"] += 1
                suspicious_files["drinking+phone"].append(f"{split}/{f}")
            if 5 in classes_in_file and 4 in classes_in_file:
                suspicious["smoking+phone"] += 1
                suspicious_files["smoking+phone"].append(f"{split}/{f}")
            if 6 in classes_in_file and 3 in classes_in_file:
                suspicious["yawn+drinking"] += 1
                suspicious_files["yawn+drinking"].append(f"{split}/{f}")
            if 6 in classes_in_file and 5 in classes_in_file:
                suspicious["yawn+smoking"] += 1
                suspicious_files["yawn+smoking"].append(f"{split}/{f}")
    
    for combo, count in suspicious.items():
        status = "OK" if count == 0 else f"WARN: {count} files"
        print(f"  {combo:<25} {status}")
        if count > 0 and count <= 5:
            for f in suspicious_files[combo]:
                print(f"    -> {f}")


def check_edrink_quality():
    """Deep check on newly merged edrink_ data"""
    print("\n[5] EDRINK_ DATA QUALITY CHECK")
    print("-" * 60)
    
    edrink_stats = {"files": 0, "instances": 0, "wrong_class": 0,
                    "large_bbox": 0, "tiny_bbox": 0, "multi_label": 0}
    
    for split in SPLITS:
        lbl_dir = os.path.join(DATASET, "labels", split)
        for f in os.listdir(lbl_dir):
            if not f.startswith('edrink_') or not f.endswith('.txt'):
                continue
            edrink_stats["files"] += 1
            
            with open(os.path.join(lbl_dir, f)) as fh:
                lines = [l.strip() for l in fh if l.strip()]
            
            if len(lines) > 1:
                edrink_stats["multi_label"] += 1
            
            for line in lines:
                parts = line.split()
                if len(parts) != 5: continue
                c = int(parts[0])
                x, y, w, h = map(float, parts[1:])
                
                edrink_stats["instances"] += 1
                if c != 3:
                    edrink_stats["wrong_class"] += 1
                if w * h > 0.9:
                    edrink_stats["large_bbox"] += 1
                if w * h < 0.001:
                    edrink_stats["tiny_bbox"] += 1
    
    print(f"  Total files: {edrink_stats['files']}")
    print(f"  Total instances: {edrink_stats['instances']}")
    print(f"  Wrong class (not 3): {edrink_stats['wrong_class']} {'OK' if edrink_stats['wrong_class']==0 else 'ERROR!'}")
    print(f"  Multi-label images: {edrink_stats['multi_label']}")
    print(f"  Very large bbox (>90% area): {edrink_stats['large_bbox']}")
    print(f"  Very tiny bbox (<0.1% area): {edrink_stats['tiny_bbox']}")


def check_corrupted_images():
    """Check for corrupted/broken image files (sample)"""
    print("\n[6] CORRUPTED IMAGE CHECK (sampling 500 per split)")
    print("-" * 60)
    
    import random
    random.seed(42)
    
    corrupted = []
    zero_size = []
    
    for split in SPLITS:
        img_dir = os.path.join(DATASET, "images", split)
        all_imgs = os.listdir(img_dir)
        sample = random.sample(all_imgs, min(500, len(all_imgs)))
        
        for f in sample:
            path = os.path.join(img_dir, f)
            size = os.path.getsize(path)
            if size == 0:
                zero_size.append(f"{split}/{f}")
            elif size < 100:  # less than 100 bytes is suspicious
                corrupted.append(f"{split}/{f} ({size} bytes)")
    
    print(f"  Zero-size files: {len(zero_size)}")
    print(f"  Suspiciously small files (<100 bytes): {len(corrupted)}")
    if corrupted:
        for c in corrupted[:5]:
            print(f"    {c}")
    if not corrupted and not zero_size:
        print("  OK")


def check_yawn_labels():
    """Verify yawn labels are NOT in the eye region (previous bug)"""
    print("\n[7] YAWN LABEL POSITION CHECK (previous bug verification)")
    print("-" * 60)
    
    bad_yawn = []
    total_yawn = 0
    
    for split in SPLITS:
        lbl_dir = os.path.join(DATASET, "labels", split)
        for f in os.listdir(lbl_dir):
            if not f.endswith('.txt'): continue
            with open(os.path.join(lbl_dir, f)) as fh:
                for line in fh:
                    parts = line.strip().split()
                    if len(parts) != 5: continue
                    c = int(parts[0])
                    if c == 6:  # yawn
                        total_yawn += 1
                        y_center = float(parts[2])
                        # yawn bbox should NOT be in the top 30% of image (eyes/forehead region)
                        if y_center < 0.30:
                            bad_yawn.append((f"{split}/{f}", y_center))
    
    print(f"  Total yawn instances: {total_yawn}")
    print(f"  Yawn with y_center < 0.30 (possible eye region): {len(bad_yawn)}")
    if bad_yawn:
        for f, y in bad_yawn[:10]:
            print(f"    {f}: y_center={y:.4f}")
    else:
        print("  OK - all yawn labels are below eye region")


if __name__ == "__main__":
    print("=" * 60)
    print("DEEP LABEL QUALITY CHECK")
    print("=" * 60)
    
    check_duplicates()
    check_bbox_position_by_class()
    check_label_count_anomalies()
    check_class_cooccurrence()
    check_edrink_quality()
    check_corrupted_images()
    check_yawn_labels()
    
    print("\n" + "=" * 60)
    print("CHECK COMPLETE")
    print("=" * 60)
