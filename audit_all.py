"""
Complete audit of the entire training pipeline.
Checks:
  1. Source dataset class mappings vs data.yaml
  2. merge_datasets.py mapping correctness (simulated)
  3. Existing merged data label class distribution
  4. Consistency between files in autodl_upload vs datasets
  5. pack_for_autodl.py logic
  6. train_cbam.py config
  7. yolov8_cbam.yaml nc
  8. backend config.py class names
"""
import os
from pathlib import Path
from collections import defaultdict

BASE = Path(r"E:/GraduationProject")

# ============================================================
# 1. Source datasets: read data.yaml, extract class names list
# ============================================================
print("=" * 70)
print("SECTION 1: Source Dataset Class Names (from data.yaml)")
print("=" * 70)

source_datasets = {
    "distracted_drive": BASE / "datasets" / "distracted_drive",
    "driver_distraction": BASE / "datasets" / "driver_distraction",
    "drowsiness": BASE / "datasets" / "drowsiness",
    "driver_behavior": BASE / "datasets" / "driver_behavior",
    "driver_behaviors_v2": BASE / "datasets" / "driver_behaviors_v2",
}

source_class_names = {}
for name, path in source_datasets.items():
    yaml_path = path / "data.yaml"
    if yaml_path.exists():
        with open(yaml_path, 'r') as f:
            for line in f:
                if line.strip().startswith("names:"):
                    # Parse the names list
                    raw = line.strip().replace("names:", "").strip()
                    # Format: ['class1', 'class2', ...]
                    if raw.startswith("["):
                        names = [n.strip().strip("'\"") for n in raw.strip("[]").split(",")]
                        source_class_names[name] = names
                    break
        nc_line = None
        with open(yaml_path, 'r') as f:
            for line in f:
                if line.strip().startswith("nc:"):
                    nc_line = int(line.strip().split(":")[1].strip())
                    break
        names = source_class_names.get(name, [])
        print(f"\n  {name}:")
        print(f"    nc = {nc_line}")
        print(f"    names ({len(names)}) = {names}")
        if nc_line and len(names) != nc_line:
            print(f"    [ERROR] nc={nc_line} but len(names)={len(names)} !")
    else:
        print(f"\n  {name}: data.yaml NOT FOUND")

# ============================================================
# 2. Verify merge_datasets.py mapping correctness
# ============================================================
print("\n" + "=" * 70)
print("SECTION 2: Mapping Verification (merge_datasets.py)")
print("=" * 70)

# Target: 7 classes
TARGET = {0: "awake", 1: "distracted", 2: "fatigue", 3: "drinking", 4: "phone", 5: "smoking", 6: "yawn"}

# Current mappings from merge_datasets.py (after last fix)
CLASS_MAPPINGS = {
    "distracted_drive": {
        "c0 - Safe Driving": 0,
        "c1 - Texting": 4,
        "c2 - Talking on the phone": 4,
        "c3 - Operating the Radio": 1,
        "c4 - Drinking": 3,
        "c5 - Reaching Behind": 1,
        "c6 - Hair and Makeup": 1,
        "c7 - Talking to Passenger": 1,
        "d0 - Eyes Closed": 2,
        "d1 - Yawning": 6,
        "d2 - Nodding Off": 2,
        "d3 - Eyes Open": 0,
    },
    "driver_distraction": {
        "Drinking": 3,
        "Driver": 0,
        "Driver ": 0,
        "Driver Looking away": 1,
        "Driver Reaching behind": 1,
        "Driver looking away": 1,
        "Driver talking on phone": 4,
        "Eyes Closed": 2,
        "Eyes Open": 0,
        "Mobile": 4,
        "Seat Belt": None,
        "Texting": 4,
        "Yawning": 6,
    },
    "drowsiness": {
        "Eyes_closed": 2,
        "Eyes_open": 0,
        "Normal_face": None,
        "Talking": 1,
        "Yawning": 6,
    },
    "driver_behaviors_v2": {
        "use_id_mapping": True,
        5: 5,
        10: 5,
    },
}

for ds_name in ["distracted_drive", "driver_distraction", "drowsiness"]:
    src_names = source_class_names.get(ds_name, [])
    mapping = CLASS_MAPPINGS.get(ds_name, {})
    mapping_keys = list(mapping.keys())

    print(f"\n  [{ds_name}]")
    print(f"    Source class names (from data.yaml): {src_names}")
    print(f"    Mapping keys (from script):          {mapping_keys}")

    all_ok = True
    for idx, src_name in enumerate(src_names):
        if idx < len(mapping_keys):
            map_key = mapping_keys[idx]
            mapped_to = mapping[map_key]
            match = (src_name == map_key)
            target_name = TARGET.get(mapped_to, "IGNORED") if mapped_to is not None else "IGNORED"
            status = "OK" if match else "MISMATCH!"
            if not match:
                all_ok = False
            print(f"      ID {idx}: src='{src_name}' | key='{map_key}' | -> {mapped_to} ({target_name}) [{status}]")
        else:
            print(f"      ID {idx}: src='{src_name}' | NO MAPPING KEY [ERROR]")
            all_ok = False

    if all_ok:
        print(f"    RESULT: ALL OK")
    else:
        print(f"    RESULT: *** HAS ERRORS ***")

# driver_behaviors_v2: ID-based mapping
ds_name = "driver_behaviors_v2"
src_names = source_class_names.get(ds_name, [])
mapping = CLASS_MAPPINGS[ds_name]
print(f"\n  [{ds_name}] (ID-based mapping)")
print(f"    Source class names: {src_names}")
print(f"    Only keeping: ID 5 ('{src_names[5] if len(src_names)>5 else '?'}') -> 5 (smoking)")
print(f"                  ID 10 ('{src_names[10] if len(src_names)>10 else '?'}') -> 5 (smoking)")
print(f"    All other classes: IGNORED")

# ============================================================
# 3. Check DATASETS dict in merge_datasets.py
# ============================================================
print("\n" + "=" * 70)
print("SECTION 3: DATASETS dict vs CLASS_MAPPINGS")
print("=" * 70)

DATASETS_IN_SCRIPT = ["distracted_drive", "driver_distraction", "drowsiness", "driver_behaviors_v2"]
MAPPINGS_IN_SCRIPT = ["distracted_drive", "driver_distraction", "drowsiness", "driver_behavior", "driver_behaviors_v2"]

print(f"  DATASETS dict lists:     {DATASETS_IN_SCRIPT}")
print(f"  CLASS_MAPPINGS dict has: {MAPPINGS_IN_SCRIPT}")

# driver_behavior has a mapping but is NOT in DATASETS
if "driver_behavior" not in DATASETS_IN_SCRIPT and "driver_behavior" in MAPPINGS_IN_SCRIPT:
    print(f"\n  [WARN] 'driver_behavior' has mapping but is NOT in DATASETS dict!")
    print(f"         This dataset ({2762} images) is being EXCLUDED from training.")
    print(f"         It contains: drinking_and_eating, phone_useg, sleeping")

# ============================================================
# 4. Scan existing merged labels for class distribution
# ============================================================
print("\n" + "=" * 70)
print("SECTION 4: Existing autodl_upload/merged_dataset_v2 Label Distribution")
print("=" * 70)

autodl_merged = BASE / "autodl_upload" / "merged_dataset_v2"
for split in ["train", "valid", "test"]:
    labels_dir = autodl_merged / "labels" / split
    if not labels_dir.exists():
        print(f"\n  {split}: labels directory MISSING")
        continue
    
    class_counts = defaultdict(int)
    total_files = 0
    empty_files = 0
    for lbl_file in labels_dir.glob("*.txt"):
        total_files += 1
        has_content = False
        with open(lbl_file) as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) >= 5:
                    cid = int(parts[0])
                    class_counts[cid] += 1
                    has_content = True
        if not has_content:
            empty_files += 1
    
    print(f"\n  {split}: {total_files} label files, {empty_files} empty")
    for cid in sorted(class_counts.keys()):
        name = TARGET.get(cid, f"UNKNOWN({cid})")
        print(f"    {cid} {name:12}: {class_counts[cid]}")

# ============================================================
# 5. Check yolov8_cbam.yaml consistency
# ============================================================
print("\n" + "=" * 70)
print("SECTION 5: yolov8_cbam.yaml Verification")
print("=" * 70)

for loc_name, yaml_path in [
    ("backend", BASE / "backend" / "yolov8_cbam.yaml"),
    ("autodl_upload", BASE / "autodl_upload" / "yolov8_cbam.yaml"),
]:
    if yaml_path.exists():
        with open(yaml_path) as f:
            content = f.read()
        # Find nc
        for line in content.splitlines():
            if line.strip().startswith("nc:"):
                nc = line.strip().split(":")[1].strip().split("#")[0].strip()
                print(f"  {loc_name}/yolov8_cbam.yaml: nc = {nc}")
                if nc != "7":
                    print(f"    [ERROR] nc should be 7!")
                break
    else:
        print(f"  {loc_name}/yolov8_cbam.yaml: NOT FOUND")

# ============================================================
# 6. Check data.yaml in autodl_upload
# ============================================================
print("\n" + "=" * 70)
print("SECTION 6: autodl_upload data.yaml Verification")
print("=" * 70)

data_yaml = BASE / "autodl_upload" / "merged_dataset_v2" / "data.yaml"
if data_yaml.exists():
    with open(data_yaml) as f:
        content = f.read()
    print(f"  Contents:\n{content}")
    # Check nc
    for line in content.splitlines():
        if line.strip().startswith("nc:"):
            nc = line.strip().split(":")[1].strip()
            if nc != "7":
                print(f"  [ERROR] nc should be 7, got {nc}")
            else:
                print(f"  nc = 7: OK")
else:
    print(f"  data.yaml NOT FOUND")

# ============================================================
# 7. Check backend config consistency
# ============================================================
print("\n" + "=" * 70)
print("SECTION 7: Backend config.py Verification")
print("=" * 70)

config_path = BASE / "backend" / "config.py"
if config_path.exists():
    with open(config_path) as f:
        content = f.read()
    # Extract violation_classes
    import re
    match = re.search(r'violation_classes.*?\[(.*?)\]', content, re.DOTALL)
    if match:
        classes_raw = match.group(1)
        classes = [c.strip().strip('"').strip("'") for c in classes_raw.split(",") if c.strip()]
        print(f"  violation_classes = {classes}")
        expected_violations = {"fatigue", "phone", "smoking", "distracted", "yawn", "drinking"}
        if set(classes) == expected_violations:
            print(f"  Matches expected violations: OK")
        else:
            print(f"  [WARN] Expected: {expected_violations}")
    
    # Extract model_path
    match = re.search(r'model_path.*?=\s*"(.*?)"', content)
    if match:
        print(f"  model_path = \"{match.group(1)}\"")
    
    # Extract confidence  
    match = re.search(r'default_confidence.*?=\s*([\d.]+)', content)
    if match:
        print(f"  default_confidence = {match.group(1)}")
    match = re.search(r'default_iou.*?=\s*([\d.]+)', content)
    if match:
        print(f"  default_iou = {match.group(1)}")
else:
    print(f"  config.py NOT FOUND")

# ============================================================
# 8. Check detection_service.py CLASS_COLORS
# ============================================================
print("\n" + "=" * 70)
print("SECTION 8: detection_service.py CLASS_COLORS")
print("=" * 70)

det_svc = BASE / "backend" / "services" / "detection_service.py"
if det_svc.exists():
    with open(det_svc) as f:
        content = f.read()
    match = re.search(r'CLASS_COLORS\s*=\s*\{(.*?)\}', content, re.DOTALL)
    if match:
        colors_block = match.group(1)
        color_classes = re.findall(r"'(\w+)'", colors_block)
        print(f"  CLASS_COLORS keys: {color_classes}")
        expected_7 = {"fatigue", "drinking", "phone", "smoking", "distracted", "yawn", "awake"}
        if set(color_classes) == expected_7:
            print(f"  Matches 7-class model: OK")
        else:
            missing = expected_7 - set(color_classes)
            extra = set(color_classes) - expected_7
            if missing:
                print(f"  [WARN] Missing: {missing}")
            if extra:
                print(f"  [WARN] Extra: {extra}")

# ============================================================
# 9. Check train_cbam.py settings
# ============================================================
print("\n" + "=" * 70)
print("SECTION 9: train_cbam.py Settings Verification")
print("=" * 70)

for loc, path in [
    ("autodl_upload", BASE / "autodl_upload" / "train_cbam.py"),
    ("run_exp", BASE / "run_exp" / "train_cbam.py"),
]:
    if path.exists():
        with open(path) as f:
            content = f.read()
        print(f"\n  [{loc}/train_cbam.py]")
        # Check name parameter
        match = re.search(r'name\s*=\s*"(.*?)"', content)
        if match:
            print(f"    name = \"{match.group(1)}\"")
        # Check data path
        match = re.search(r'DATA_PATH\s*=.*merged_dataset_v2.*data\.yaml', content)
        if match:
            print(f"    DATA_PATH: uses merged_dataset_v2 OK")
        # Check pretrained
        if "pretrained=True" in content:
            print(f"    [WARN] pretrained=True -- CBAM custom arch should NOT use pretrained (ignored for YAML-built models anyway)")
        else:
            print(f"    pretrained: not set (OK for YAML-built model)")

# ============================================================
# 10. Check pack_for_autodl.py copies correct data
# ============================================================
print("\n" + "=" * 70)
print("SECTION 10: pack_for_autodl.py Sources")
print("=" * 70)

pack_path = BASE / "pack_for_autodl.py"
if pack_path.exists():
    with open(pack_path) as f:
        content = f.read()
    
    # Check it copies from datasets/merged_dataset_v2
    if "datasets" in content and "merged_dataset_v2" in content:
        print(f"  Dataset source: datasets/merged_dataset_v2 OK")
    
    # Check it copies train_cbam.py from run_exp
    if "run_exp" in content and "train_cbam.py" in content:
        print(f"  train_cbam.py source: run_exp/train_cbam.py OK")
    
    # Check it copies yolov8_cbam.yaml from backend
    if "backend" in content and "yolov8_cbam.yaml" in content:
        print(f"  yolov8_cbam.yaml source: backend/yolov8_cbam.yaml OK")

# ============================================================
# 11. Verify image/label count match in autodl_upload
# ============================================================
print("\n" + "=" * 70)
print("SECTION 11: Image/Label Count Match (autodl_upload)")
print("=" * 70)

for split in ["train", "valid", "test"]:
    img_dir = autodl_merged / "images" / split
    lbl_dir = autodl_merged / "labels" / split
    if img_dir.exists() and lbl_dir.exists():
        imgs = set(p.stem for p in img_dir.iterdir() if p.is_file())
        lbls = set(p.stem for p in lbl_dir.iterdir() if p.is_file())
        img_only = imgs - lbls
        lbl_only = lbls - imgs
        print(f"  {split}: {len(imgs)} images, {len(lbls)} labels")
        if img_only:
            print(f"    [WARN] {len(img_only)} images have NO label")
        if lbl_only:
            print(f"    [ERROR] {len(lbl_only)} labels have NO image!")
        if not img_only and not lbl_only:
            # They match in count but also by name
            if imgs == lbls:
                print(f"    Perfect 1:1 match: OK")
            else:
                print(f"    [ERROR] names mismatch!")
    else:
        print(f"  {split}: directory missing!")

# ============================================================
# 12. Stale scripts check
# ============================================================
print("\n" + "=" * 70)
print("SECTION 12: Stale/Conflicting Scripts")
print("=" * 70)

stale = BASE / "run_exp" / "train_autodl.py"
if stale.exists():
    with open(stale) as f:
        content = f.read()
    if "8class" in content or "8 classes" in content.lower() or "yolov8n.pt" in content:
        print(f"  [WARN] run_exp/train_autodl.py references 8-class or yolov8n.pt -- stale script")
    else:
        print(f"  run_exp/train_autodl.py OK")

stale2 = BASE / "run_exp" / "train_autodl_cbam.py"
if stale2.exists():
    with open(stale2) as f:
        content = f.read()
    if "8class" in content:
        print(f"  [WARN] run_exp/train_autodl_cbam.py references 8class -- stale output name")
    if "/root/data.yaml" in content:
        print(f"  [WARN] run_exp/train_autodl_cbam.py uses /root/data.yaml -- wrong path for bundled dataset")

balance_script = BASE / "datasets" / "balance_dataset.py"
if balance_script.exists():
    with open(balance_script) as f:
        content = f.read()
    if "8" in content and "head_drop" in content:
        print(f"  [WARN] balance_dataset.py still uses 8-class definitions (head_drop, drowsy)")
    if "merged_dataset" in content and "merged_dataset_v2" not in content:
        print(f"  [WARN] balance_dataset.py reads from merged_dataset (old), not merged_dataset_v2")

print("\n" + "=" * 70)
print("AUDIT COMPLETE")
print("=" * 70)
