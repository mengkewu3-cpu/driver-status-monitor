import os

# 检查 balanced_dataset 中图片和标签是否对应
images_dir = 'E:/GraduationProject/datasets/balanced_dataset/images/train'
labels_dir = 'E:/GraduationProject/datasets/balanced_dataset/labels/train'

names = ['awake', 'distracted', 'drowsy', 'drinking', 'head_drop', 'phone', 'smoking', 'yawn']

# 获取前10个文件检查
image_files = [f for f in os.listdir(images_dir) if f.endswith('.jpg')][:10]
label_files = [f for f in os.listdir(labels_dir) if f.endswith('.txt')][:10]

print("=== 图片文件列表 (前10个) ===")
for f in image_files:
    print(f"  {f}")

print("\n=== 标签文件列表 (前10个) ===")
for f in label_files:
    print(f"  {f}")

# 检查一一对应关系
print("\n=== 检查图片-标签对应 ===")
matched = 0
mismatched = 0
missing_labels = []
missing_images = []

for img_file in image_files:
    label_file = img_file.replace('.jpg', '.txt')
    label_path = os.path.join(labels_dir, label_file)
    img_path = os.path.join(images_dir, img_file)

    if os.path.exists(label_path) and os.path.exists(img_path):
        matched += 1
    else:
        mismatched += 1
        if not os.path.exists(label_path):
            missing_labels.append(img_file)
        if not os.path.exists(img_path):
            missing_images.append(label_file)

print(f"  匹配: {matched}")
print(f"  不匹配: {mismatched}")
if missing_labels:
    print(f"  缺失标签的图片: {missing_labels[:3]}")
if missing_images:
    print(f"  缺失图片的标签: {missing_images[:3]}")

# 检查一些 oversample 文件是否存在
print("\n=== 检查 oversample 文件 ===")
oversample_files = [f for f in os.listdir(labels_dir) if f.startswith('oversample')][:5]
for f in oversample_files:
    img_name = f.replace('.txt', '.jpg')
    img_path = os.path.join(images_dir, img_name)
    print(f"  {f}: 图片存在={os.path.exists(img_path)}")
