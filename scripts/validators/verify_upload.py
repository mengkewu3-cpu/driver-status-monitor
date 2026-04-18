"""Final verification of autodl_upload directory"""
import os
import yaml

base = r"e:\GraduationProject\autodl_upload"

print("=" * 60)
print("  AutoDL Upload Final Verification")
print("=" * 60)

errors = []

# 1. Check all required files exist
print("\n[1] Required files:")
required = ["train_cbam.py", "setup_cbam.py", "yolov8_cbam.yaml"]
for f in required:
    p = os.path.join(base, f)
    if os.path.exists(p):
        print(f"  OK  {f} ({os.path.getsize(p):,} bytes)")
    else:
        print(f"  MISSING  {f}")
        errors.append(f"Missing file: {f}")

# 2. Check dataset structure
print("\n[2] Dataset structure:")
ds = os.path.join(base, "merged_dataset_v2")
for split in ["train", "valid", "test"]:
    img_dir = os.path.join(ds, "images", split)
    lbl_dir = os.path.join(ds, "labels", split)
    ic = len(os.listdir(img_dir)) if os.path.exists(img_dir) else 0
    lc = len(os.listdir(lbl_dir)) if os.path.exists(lbl_dir) else 0
    status = "OK" if ic == lc and ic > 0 else "ERROR"
    print(f"  {status}  {split}: images={ic}, labels={lc}")
    if ic != lc:
        errors.append(f"{split}: image/label mismatch ({ic} vs {lc})")

# 3. Check data.yaml
print("\n[3] data.yaml content:")
yaml_path = os.path.join(ds, "data.yaml")
with open(yaml_path, "r", encoding="utf-8") as f:
    config = yaml.safe_load(f)
print(f"  path: {config.get('path')}")
print(f"  nc: {config.get('nc')}")
print(f"  names: {config.get('names')}")
if config.get("nc") != 7:
    errors.append(f"data.yaml nc={config.get('nc')}, expected 7")
if len(config.get("names", {})) != 7:
    errors.append(f"data.yaml has {len(config.get('names', {}))} classes, expected 7")

# 4. Check yolov8_cbam.yaml
print("\n[4] yolov8_cbam.yaml:")
with open(os.path.join(base, "yolov8_cbam.yaml"), "r", encoding="utf-8") as f:
    model_config = yaml.safe_load(f)
print(f"  nc: {model_config.get('nc')}")
has_cbam = False
for layer in model_config.get("backbone", []):
    if "CBAM" in str(layer):
        has_cbam = True
        break
print(f"  CBAM in backbone: {'YES' if has_cbam else 'NO'}")
if model_config.get("nc") != 7:
    errors.append(f"yolov8_cbam.yaml nc={model_config.get('nc')}, expected 7")
if not has_cbam:
    errors.append("CBAM not found in model backbone")

# 5. Check train_cbam.py references
print("\n[5] train_cbam.py path references:")
with open(os.path.join(base, "train_cbam.py"), "r", encoding="utf-8") as f:
    train_content = f.read()
if "merged_dataset_v2" in train_content and "data.yaml" in train_content:
    print("  OK  data path references correct")
else:
    print("  ERROR  data path references may be wrong")
    errors.append("train_cbam.py data path issue")
if "yolov8_cbam.yaml" in train_content:
    print("  OK  model config reference correct")
else:
    errors.append("train_cbam.py model config issue")
if "pretrained=True" in train_content:
    print("  WARN  pretrained=True with custom YAML (may cause issues)")
    errors.append("pretrained=True with custom model YAML")
else:
    print("  OK  no pretrained=True (correct for custom YAML)")
if "8class" in train_content:
    errors.append("train_cbam.py still references 8class")
    print("  ERROR  still references 8class")
else:
    print("  OK  7class naming")

# Summary
print("\n" + "=" * 60)
if errors:
    print(f"  FAILED - {len(errors)} issue(s) found:")
    for e in errors:
        print(f"    - {e}")
else:
    print("  ALL CHECKS PASSED - Ready for AutoDL upload!")
print("=" * 60)
