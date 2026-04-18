import os

base_dir = r"e:\GraduationProject\datasets\merged_dataset_v2"
cleaned_lines_count = 0
modified_files_count = 0

print("=== 开始清除内部格式损坏行 ===")

for split in ["train", "valid", "test"]:
    lbl_dir = os.path.join(base_dir, "labels", split)
    if not os.path.exists(lbl_dir): continue
    
    for lbl_file in os.listdir(lbl_dir):
        if not lbl_file.endswith(".txt"): continue
        path = os.path.join(lbl_dir, lbl_file)
        
        with open(path, "r", encoding="utf-8") as f:
            lines = f.readlines()
            
        valid_lines = []
        is_modified = False
        
        for line in lines:
            parts = line.strip().split()
            # 只有严格等于 5 个元素的行才被保留
            if parts and len(parts) == 5:
                # 检查是否都能转成数字，防止混入乱码
                try:
                    cls_id = int(parts[0])
                    coords = [float(x) for x in parts[1:]]
                    valid_lines.append(line)
                except ValueError:
                    is_modified = True
                    cleaned_lines_count += 1
            elif parts: # 非空行但长度不对
                is_modified = True
                cleaned_lines_count += 1
                
        # 如果文件发生了变化，重新写入
        if is_modified:
            with open(path, "w", encoding="utf-8") as f:
                f.writelines(valid_lines)
            modified_files_count += 1

print(f"\n✅ 清理完毕。共计从 {modified_files_count} 个文件中抹除了 {cleaned_lines_count} 行格式畸形的倒刺数据！")
