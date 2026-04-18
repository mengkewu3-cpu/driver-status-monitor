import os

# 在 merged_dataset 中找有 smoking (class=6) 标签的文件
merged_labels = 'E:/GraduationProject/datasets/merged_dataset/labels/train'
roboflow_labels = 'E:/GraduationProject/datasets/roboflow_download/train/labels'

files = os.listdir(merged_labels)

# 找有 class=6 的 mobile_detection 文件
for f in files[:5000]:
    if 'mobile_detection' not in f or not f.endswith('.txt'):
        continue

    path = os.path.join(merged_labels, f)
    with open(path, 'r') as file:
        content = file.read()

    # 检查是否有 class=6
    if '\n6 ' in content or content.startswith('6 '):
        print(f"=== {f} ===")
        print(f"合并后标签: {content[:100]}")

        # 找原始文件
        # mobile_detection_LA_mp4-100 -> 5_6312304681787852795_mp4-100
        # 或者直接用文件名中的 mp4 编号搜索
        parts = f.split('_mp4-')
        if len(parts) > 1:
            mp4_num = parts[1].split('_')[0]
            # 搜索原始标签
            for orig_f in os.listdir(roboflow_labels):
                if f'mp4-{mp4_num}' in orig_f:
                    orig_path = os.path.join(roboflow_labels, orig_f)
                    with open(orig_path, 'r') as file:
                        orig_content = file.read()
                    print(f"原始标签 ({orig_f}): {orig_content[:100]}")
                    print()
                    break
