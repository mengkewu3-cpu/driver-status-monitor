"""Quick dataset verification script"""
import os
from collections import Counter

base = r"e:\GraduationProject\datasets\merged_dataset_v2"

# 1. Count images and labels per split
print("=" * 50)
print("1. File counts per split")
print("=" * 50)
for split in ["train", "valid", "test"]:
    img_dir = os.path.join(base, "images", split)
    lbl_dir = os.path.join(base, "labels", split)
    img_count = len(os.listdir(img_dir)) if os.path.exists(img_dir) else 0
    lbl_count = len(os.listdir(lbl_dir)) if os.path.exists(lbl_dir) else 0
    print(f"  {split}: images={img_count}, labels={lbl_count}, match={'YES' if img_count == lbl_count else 'NO !!!'}")

# 2. Check class distribution across all labels
print("\n" + "=" * 50)
print("2. Class distribution (all splits)")
print("=" * 50)
class_counter = Counter()
invalid_files = []
empty_labels = 0
max_class_id = -1

for split in ["train", "valid", "test"]:
    lbl_dir = os.path.join(base, "labels", split)
    if not os.path.exists(lbl_dir):
        continue
    for fname in os.listdir(lbl_dir):
        fpath = os.path.join(lbl_dir, fname)
        with open(fpath, "r") as f:
            lines = f.readlines()
        if len(lines) == 0:
            empty_labels += 1
            continue
        for line in lines:
            parts = line.strip().split()
            if len(parts) < 5:
                invalid_files.append((fname, "insufficient fields"))
                continue
            try:
                cls_id = int(parts[0])
                class_counter[cls_id] += 1
                if cls_id > max_class_id:
                    max_class_id = cls_id
                # Validate bbox values
                coords = [float(x) for x in parts[1:5]]
                for c in coords:
                    if c < 0 or c > 1:
                        invalid_files.append((fname, f"bbox out of range: {c}"))
            except ValueError:
                invalid_files.append((fname, "parse error"))

names = {0: "awake", 1: "distracted", 2: "fatigue", 3: "drinking", 4: "phone", 5: "smoking", 6: "yawn"}
for cls_id in sorted(class_counter.keys()):
    name = names.get(cls_id, f"UNKNOWN_CLASS_{cls_id}")
    print(f"  Class {cls_id} ({name}): {class_counter[cls_id]}")

print(f"\n  Max class ID: {max_class_id}")
print(f"  Empty label files: {empty_labels}")

# 3. Check for orphan images (no matching label) and vice versa
print("\n" + "=" * 50)
print("3. Orphan check (image without label / label without image)")
print("=" * 50)
for split in ["train", "valid", "test"]:
    img_dir = os.path.join(base, "images", split)
    lbl_dir = os.path.join(base, "labels", split)
    img_stems = {os.path.splitext(f)[0] for f in os.listdir(img_dir)}
    lbl_stems = {os.path.splitext(f)[0] for f in os.listdir(lbl_dir)}
    no_label = img_stems - lbl_stems
    no_image = lbl_stems - img_stems
    print(f"  {split}: images_without_label={len(no_label)}, labels_without_image={len(no_image)}")

# 4. Invalid files
print("\n" + "=" * 50)
print(f"4. Invalid label entries: {len(invalid_files)}")
print("=" * 50)
if invalid_files:
    for f, reason in invalid_files[:20]:
        print(f"  {f}: {reason}")
    if len(invalid_files) > 20:
        print(f"  ... and {len(invalid_files) - 20} more")

# 5. Check data.yaml path
print("\n" + "=" * 50)
print("5. data.yaml path check (for cloud training)")
print("=" * 50)
import yaml
yaml_path = os.path.join(base, "data.yaml")
with open(yaml_path, "r") as f:
    config = yaml.safe_load(f)
print(f"  path: {config.get('path', 'NOT SET')}")
print(f"  nc: {config.get('nc', 'NOT SET')}")
if config.get("path", "").startswith("E:"):
    print("  ⚠️  WARNING: path is absolute Windows path - needs to change for cloud!")
else:
    print("  ✅ Path looks OK for cloud")

print("\n" + "=" * 50)
print("SUMMARY")
print("=" * 50)
total = sum(class_counter.values())
print(f"  Total annotations: {total}")
print(f"  Classes found: {len(class_counter)}")
has_issues = False
if max_class_id > 6:
    print(f"  ❌ Found class IDs > 6 (max was {max_class_id}) - POLLUTED DATA!")
    has_issues = True
if invalid_files:
    print(f"  ❌ {len(invalid_files)} invalid label entries")
    has_issues = True
if not has_issues:
    print("  ✅ No critical issues found")
