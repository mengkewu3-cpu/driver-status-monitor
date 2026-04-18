import os

base_dir = r"e:\GraduationProject\datasets\merged_dataset_v2"
found = 0

print("=== 损坏行示例 ===")
for split in ["train", "valid", "test"]:
    lbl_dir = os.path.join(base_dir, "labels", split)
    if not os.path.exists(lbl_dir): continue
    
    for lbl_file in os.listdir(lbl_dir):
        if not lbl_file.endswith(".txt"): continue
        path = os.path.join(lbl_dir, lbl_file)
        
        with open(path, "r", encoding="utf-8") as f:
            lines = f.readlines()
            
        for i, line in enumerate(lines):
            parts = line.strip().split()
            if parts and len(parts) != 5:
                print(f"文件: {split}/labels/{lbl_file} (第 {i+1} 行)")
                print(f"内容: '{line.strip()}'\n")
                found += 1
                if found >= 3:
                    break
        if found >= 3:
            break
    if found >= 3:
        break
