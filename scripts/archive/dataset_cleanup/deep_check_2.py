"""
Second-pass deep check - find remaining issues
1. awake/distracted fullscreen bboxes
2. Data leakage (same image in train AND valid/test)
3. Overlapping duplicate bboxes within same image
4. Extreme aspect ratio bboxes
5. data.yaml correctness
6. Class distribution skew between splits
7. Image resolution check (sample)
"""
import os
from collections import defaultdict
from PIL import Image
import random

random.seed(42)

DATASET = "autodl_upload/merged_dataset_v2"
CLASSES = ["awake", "distracted", "fatigue", "drinking", "phone", "smoking", "yawn"]
SPLITS = ["train", "valid", "test"]


def check_remaining_fullscreen():
    """awake and distracted still have fullscreen bboxes"""
    print("\n[1] REMAINING FULLSCREEN BBOXES (w>0.95 AND h>0.95)")
    print("-" * 60)
    
    fullscreen = defaultdict(list)
    for split in SPLITS:
        lbl_dir = os.path.join(DATASET, "labels", split)
        for f in os.listdir(lbl_dir):
            if not f.endswith('.txt'): continue
            with open(os.path.join(lbl_dir, f)) as fh:
                for line in fh:
                    parts = line.strip().split()
                    if len(parts) != 5: continue
                    c = int(parts[0])
                    w, h = float(parts[3]), float(parts[4])
                    if w > 0.95 and h > 0.95:
                        fullscreen[c].append(f"{split}/{f}")
    
    for c, files in sorted(fullscreen.items()):
        print(f"  {CLASSES[c]}: {len(files)} fullscreen bboxes")
        for f in files[:3]:
            print(f"    {f}")
    if not fullscreen:
        print("  None found. OK")


def check_data_leakage():
    """Check if any image appears in both train and valid/test"""
    print("\n[2] DATA LEAKAGE CHECK (train vs valid/test overlap)")
    print("-" * 60)
    
    # Use image hash to detect duplicates across splits
    def get_hashes(split, sample_size=None):
        img_dir = os.path.join(DATASET, "images", split)
        files = os.listdir(img_dir)
        if sample_size:
            files = random.sample(files, min(sample_size, len(files)))
        hashes = {}
        for f in files:
            try:
                h = hash(open(os.path.join(img_dir, f), 'rb').read())
                hashes[h] = f
            except:
                pass
        return hashes
    
    # Hash ALL valid and test images
    valid_hashes = get_hashes("valid")
    test_hashes = get_hashes("test")
    # Sample train for speed
    train_hashes = get_hashes("train", sample_size=5000)
    
    train_valid_overlap = set(train_hashes.keys()) & set(valid_hashes.keys())
    train_test_overlap = set(train_hashes.keys()) & set(test_hashes.keys())
    valid_test_overlap = set(valid_hashes.keys()) & set(test_hashes.keys())
    
    print(f"  train-valid overlap: {len(train_valid_overlap)} (sampled 5000 train)")
    if train_valid_overlap:
        for h in list(train_valid_overlap)[:3]:
            print(f"    train/{train_hashes[h]} <-> valid/{valid_hashes[h]}")
    
    print(f"  train-test overlap: {len(train_test_overlap)} (sampled 5000 train)")
    if train_test_overlap:
        for h in list(train_test_overlap)[:3]:
            print(f"    train/{train_hashes[h]} <-> test/{test_hashes[h]}")
    
    print(f"  valid-test overlap: {len(valid_test_overlap)}")
    if valid_test_overlap:
        for h in list(valid_test_overlap)[:3]:
            print(f"    valid/{valid_hashes[h]} <-> test/{test_hashes[h]}")
    
    if not train_valid_overlap and not train_test_overlap and not valid_test_overlap:
        print("  No leakage detected. OK")


def check_duplicate_bboxes():
    """Check overlapping duplicate bboxes within same image"""
    print("\n[3] DUPLICATE BBOXES WITHIN SAME IMAGE (IoU > 0.9)")
    print("-" * 60)
    
    def iou(b1, b2):
        x1, y1, w1, h1 = b1
        x2, y2, w2, h2 = b2
        # Convert to corners
        l1, r1 = x1 - w1/2, x1 + w1/2
        t1, b_1 = y1 - h1/2, y1 + h1/2
        l2, r2 = x2 - w2/2, x2 + w2/2
        t2, b_2 = y2 - h2/2, y2 + h2/2
        
        inter_l = max(l1, l2)
        inter_r = min(r1, r2)
        inter_t = max(t1, t2)
        inter_b = min(b_1, b_2)
        
        if inter_r <= inter_l or inter_b <= inter_t:
            return 0
        
        inter = (inter_r - inter_l) * (inter_b - inter_t)
        union = w1*h1 + w2*h2 - inter
        return inter / union if union > 0 else 0
    
    dup_count = 0
    dup_files = []
    
    for split in SPLITS:
        lbl_dir = os.path.join(DATASET, "labels", split)
        for f in os.listdir(lbl_dir):
            if not f.endswith('.txt'): continue
            with open(os.path.join(lbl_dir, f)) as fh:
                bboxes = []
                for line in fh:
                    parts = line.strip().split()
                    if len(parts) != 5: continue
                    c = int(parts[0])
                    coords = tuple(map(float, parts[1:]))
                    bboxes.append((c, coords))
            
            # Check all pairs of same-class bboxes
            for i in range(len(bboxes)):
                for j in range(i+1, len(bboxes)):
                    if bboxes[i][0] == bboxes[j][0]:  # same class
                        if iou(bboxes[i][1], bboxes[j][1]) > 0.9:
                            dup_count += 1
                            if len(dup_files) < 5:
                                dup_files.append(f"{split}/{f} class={CLASSES[bboxes[i][0]]}")
    
    print(f"  Duplicate bbox pairs found: {dup_count}")
    if dup_files:
        for d in dup_files:
            print(f"    {d}")
    if dup_count == 0:
        print("  OK")


def check_extreme_aspect_ratio():
    """Find bboxes with extreme aspect ratios"""
    print("\n[4] EXTREME ASPECT RATIO BBOXES (w/h > 8 or h/w > 8)")
    print("-" * 60)
    
    extreme = []
    for split in SPLITS:
        lbl_dir = os.path.join(DATASET, "labels", split)
        for f in os.listdir(lbl_dir):
            if not f.endswith('.txt'): continue
            with open(os.path.join(lbl_dir, f)) as fh:
                for line in fh:
                    parts = line.strip().split()
                    if len(parts) != 5: continue
                    c = int(parts[0])
                    w, h = float(parts[3]), float(parts[4])
                    if h > 0 and w > 0:
                        ratio = max(w/h, h/w)
                        if ratio > 8:
                            extreme.append((f"{split}/{f}", CLASSES[c], f"{w:.4f}x{h:.4f}", f"ratio={ratio:.1f}"))
    
    print(f"  Found: {len(extreme)}")
    for e in extreme[:10]:
        print(f"    {e[0]}: {e[1]} size={e[2]} {e[3]}")
    if not extreme:
        print("  OK")


def check_data_yaml():
    """Verify data.yaml is correct"""
    print("\n[5] DATA.YAML VERIFICATION")
    print("-" * 60)
    
    yaml_path = os.path.join(DATASET, "data.yaml")
    if not os.path.exists(yaml_path):
        print("  ERROR: data.yaml not found!")
        return
    
    with open(yaml_path) as f:
        content = f.read()
    print(f"  Content:\n{content}")
    
    # Basic checks
    issues = []
    if "nc: 7" not in content:
        issues.append("nc should be 7")
    
    expected_names = str(CLASSES)
    if "names:" in content:
        # Check class names match
        import yaml
        try:
            data = yaml.safe_load(content)
            if data.get('nc') != 7:
                issues.append(f"nc is {data.get('nc')}, should be 7")
            if data.get('names') != CLASSES:
                issues.append(f"names mismatch: {data.get('names')} vs {CLASSES}")
        except:
            issues.append("Could not parse YAML")
    
    if issues:
        for i in issues:
            print(f"  ISSUE: {i}")
    else:
        print("  OK")


def check_split_distribution():
    """Check if class distributions are similar across splits"""
    print("\n[6] CLASS DISTRIBUTION ACROSS SPLITS")
    print("-" * 60)
    
    class_per_split = {}
    total_per_split = {}
    
    for split in SPLITS:
        lbl_dir = os.path.join(DATASET, "labels", split)
        counts = defaultdict(int)
        for f in os.listdir(lbl_dir):
            if not f.endswith('.txt'): continue
            with open(os.path.join(lbl_dir, f)) as fh:
                for line in fh:
                    parts = line.strip().split()
                    if len(parts) == 5:
                        counts[int(parts[0])] += 1
        class_per_split[split] = counts
        total_per_split[split] = sum(counts.values())
    
    print(f"  {'Class':<12}", end="")
    for s in SPLITS:
        print(f"  {s+'%':>8}", end="")
    print(f"  {'Skew?':>8}")
    
    for c in range(7):
        row = f"  {CLASSES[c]:<12}"
        pcts = []
        for s in SPLITS:
            total = total_per_split[s]
            if total > 0:
                pct = class_per_split[s].get(c, 0) / total * 100
            else:
                pct = 0
            pcts.append(pct)
            row += f"  {pct:>7.1f}%"
        
        skew = max(pcts) - min(pcts) if pcts else 0
        flag = "WARN" if skew > 10 else "OK"
        row += f"  {flag:>8}"
        print(row)


def check_image_resolution(sample_size=200):
    """Sample check image resolutions"""
    print(f"\n[7] IMAGE RESOLUTION CHECK (sampling {sample_size})")
    print("-" * 60)
    
    img_dir = os.path.join(DATASET, "images", "train")
    all_imgs = os.listdir(img_dir)
    sample = random.sample(all_imgs, min(sample_size, len(all_imgs)))
    
    widths = []
    heights = []
    tiny = []
    huge = []
    broken = []
    
    for f in sample:
        try:
            img = Image.open(os.path.join(img_dir, f))
            w, h = img.size
            widths.append(w)
            heights.append(h)
            if w < 100 or h < 100:
                tiny.append(f"{f}: {w}x{h}")
            if w > 4000 or h > 4000:
                huge.append(f"{f}: {w}x{h}")
        except Exception as e:
            broken.append(f"{f}: {str(e)}")
    
    if widths:
        print(f"  Width  range: {min(widths)} - {max(widths)}, avg={sum(widths)//len(widths)}")
        print(f"  Height range: {min(heights)} - {max(heights)}, avg={sum(heights)//len(heights)}")
    print(f"  Tiny images (<100px): {len(tiny)}")
    for t in tiny:
        print(f"    {t}")
    print(f"  Huge images (>4000px): {len(huge)}")
    print(f"  Broken/unreadable: {len(broken)}")
    for b in broken:
        print(f"    {b}")
    if not tiny and not huge and not broken:
        print("  OK")


if __name__ == "__main__":
    print("=" * 60)
    print("SECOND-PASS DEEP CHECK")
    print("=" * 60)
    
    check_remaining_fullscreen()
    check_data_leakage()
    check_duplicate_bboxes()
    check_extreme_aspect_ratio()
    check_data_yaml()
    check_split_distribution()
    check_image_resolution()
    
    print("\n" + "=" * 60)
    print("SECOND-PASS CHECK COMPLETE")
    print("=" * 60)
