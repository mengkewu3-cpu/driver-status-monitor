import os

# 简单方案：在 merged_dataset 中找有 class=6 的 mobile_detection 文件
merged_labels = 'E:/GraduationProject/datasets/merged_dataset/labels/train'
roboflow_labels = 'E:/GraduationProject/datasets/roboflow_download/train/labels'

files = os.listdir(merged_labels)

print("=== 查找 merged_dataset 中 class=6 的 mobile_detection 文件 ===\n")

found = 0
for f in files:
    if 'mobile_detection' not in f or not f.endswith('.txt'):
        continue

    path = os.path.join(merged_labels, f)
    with open(path, 'r') as file:
        content = file.read()

    # 检查是否有 class=6
    lines = content.strip().split('\n')
    for line in lines:
        parts = line.strip().split()
        if parts and int(parts[0]) == 6:
            # 找到 class=6 的文件
            print(f"合并后标签 class=6: {f}")

            # 从文件名提取 mp4 编号，查找原始标签
            # mobile_detection_5_6312304681787852795_mp4-100 -> mp4-100
            parts_name = f.split('_mp4-')
            if len(parts_name) > 1:
                mp4_id = parts_name[1].split('_')[0]
                mp4_id = 'mp4-' + mp4_id

                # 搜索原始文件
                for orig_f in os.listdir(roboflow_labels):
                    if mp4_id in orig_f:
                        orig_path = os.path.join(roboflow_labels, orig_f)
                        with open(orig_path, 'r') as file:
                            orig_content = file.read()
                        print(f"  原始标签: {orig_content[:80]}")
                        found += 1
                        break
            break

    if found >= 5:
        break

print(f"\n共找到 {found} 个样本")
