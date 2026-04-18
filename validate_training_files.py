import ast, yaml, os

print("=== Training Files Validation ===\n")

# 1. Check Python syntax
scripts = ['autodl_upload/train_cbam.py', 'autodl_upload/setup_cbam.py']
for s in scripts:
    with open(s, 'r', encoding='utf-8') as f:
        ast.parse(f.read())
    print(f"[OK] {s}: syntax valid")

# 2. Check YAML files
with open('autodl_upload/yolov8_cbam.yaml', 'r', encoding='utf-8') as f:
    model_cfg = yaml.safe_load(f)
with open('autodl_upload/merged_dataset_v2/data.yaml', 'r', encoding='utf-8') as f:
    data_cfg = yaml.safe_load(f)

print(f"[OK] yolov8_cbam.yaml: nc={model_cfg['nc']}")
print(f"[OK] data.yaml: nc={data_cfg['nc']}, names={data_cfg['names']}")

# 3. nc match
if model_cfg['nc'] == data_cfg['nc']:
    print(f"[OK] nc MATCH: {model_cfg['nc']} == {data_cfg['nc']}")
else:
    print(f"[ERROR] nc MISMATCH!")

# 4. Directory structure
dirs = [
    'autodl_upload/merged_dataset_v2/images/train',
    'autodl_upload/merged_dataset_v2/images/valid',
    'autodl_upload/merged_dataset_v2/images/test',
    'autodl_upload/merged_dataset_v2/labels/train',
    'autodl_upload/merged_dataset_v2/labels/valid',
    'autodl_upload/merged_dataset_v2/labels/test',
]
for d in dirs:
    count = len(os.listdir(d))
    print(f"[OK] {d}: {count} files")

# 5. Key params in train_cbam.py
with open('autodl_upload/train_cbam.py', 'r', encoding='utf-8') as f:
    code = f.read()

checks = {
    'imgsz': 'IMG_SIZE = 960',
    'batch': 'BATCH_SIZE = 8',
    'epochs': 'EPOCHS = 100',
    'optimizer': 'optimizer="AdamW"',
    'cls': 'cls=1.5',
    'cache': "cache='disk'",
    'scale': 'scale=0.3',
    'image_weights': 'image_weights=True',
    'copy_paste': 'copy_paste',
}
print("\n=== Key Parameters ===")
for name, pattern in checks.items():
    if name == 'copy_paste':
        if 'copy_paste=0.3' in code:
            print(f"[ERROR] copy_paste=0.3 still present!")
        else:
            print(f"[OK] copy_paste removed (correct)")
    elif pattern in code:
        print(f"[OK] {name}: {pattern}")
    else:
        print(f"[WARN] {name}: expected '{pattern}' not found")
