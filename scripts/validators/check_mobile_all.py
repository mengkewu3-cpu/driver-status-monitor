import os

merged_labels = 'E:/GraduationProject/datasets/merged_dataset/labels/train'
roboflow_labels = 'E:/GraduationProject/datasets/roboflow_download/train/labels'

# 收集所有 class ID 的样本
merged_class_map = {}  # merged_class -> [(orig_f, orig_class, orig_content), ...]

files = os.listdir(merged_labels)

print("=== 收集 mobile_detection 的 class ID 映射 ===\n")

count = 0
for f in files:
    if 'mobile_detection' not in f or not f.endswith('.txt'):
        continue

    merged_path = os.path.join(merged_labels, f)
    with open(merged_path, 'r') as file:
        merged_content = file.read().strip()

    # 从文件名提取 mp4 编号
    parts_name = f.split('_mp4-')
    if len(parts_name) < 2:
        continue
    mp4_id = 'mp4-' + parts_name[1].split('_')[0]

    # 找原始文件
    for orig_f in os.listdir(roboflow_labels):
        if mp4_id in orig_f:
            orig_path = os.path.join(roboflow_labels, orig_f)
            with open(orig_path, 'r') as file:
                orig_content = file.read().strip()

            # 解析 merged 和 orig 的对应关系
            merged_lines = merged_content.split('\n')
            orig_lines = orig_content.split('\n')

            for m_line in merged_lines:
                if not m_line.strip():
                    continue
                m_cls = int(m_line.split()[0])

                # 在 orig 中找坐标匹配的
                m_coords = m_line.split()[1:]
                for o_line in orig_lines:
                    if not o_line.strip():
                        continue
                    o_parts = o_line.strip().split()
                    o_cls = int(o_parts[0])
                    o_coords = o_parts[1:]

                    # 简单匹配：前两个坐标相同
                    if len(m_coords) >= 2 and len(o_coords) >= 2:
                        if m_coords[0] == o_coords[0] and m_coords[1] == o_coords[1]:
                            if m_cls not in merged_class_map:
                                merged_class_map[m_cls] = set()
                            merged_class_map[m_cls].add(o_cls)

            count += 1
            if count >= 20:
                break
    if count >= 20:
        break

print("merged_class -> orig_class_ids:")
for m_cls in sorted(merged_class_map.keys()):
    orig_classes = sorted(merged_class_map[m_cls])
    print(f"  {m_cls} -> {orig_classes}")
