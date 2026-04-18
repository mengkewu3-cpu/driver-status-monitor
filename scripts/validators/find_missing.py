import os

# 检查 merged_dataset 中哪些图片没有对应的标签文件
images_dir = 'E:/GraduationProject/datasets/merged_dataset/images/train'
labels_dir = 'E:/GraduationProject/datasets/merged_dataset/labels/train'

print("=== 查找无标签的图片 ===\n")

image_files = set([f.replace('.jpg', '').replace('.png', '').replace('.jpeg', '') for f in os.listdir(images_dir) if f.endswith(('.jpg', '.png', '.jpeg'))])
label_files = set([f.replace('.txt', '') for f in os.listdir(labels_dir) if f.endswith('.txt')])

missing_labels = image_files - label_files
extra_labels = label_files - image_files

print(f"图片数量: {len(image_files)}")
print(f"标签数量: {len(label_files)}")
print(f"无标签的图片: {len(missing_labels)}")
print(f"无图片的标签: {len(extra_labels)}")

print("\n=== 无标签图片示例 (前20个) ===")
for i, name in enumerate(sorted(missing_labels)[:20]):
    # 查找实际文件
    for ext in ['.jpg', '.png', '.jpeg']:
        path = os.path.join(images_dir, name + ext)
        if os.path.exists(path):
            print(f"  {name}{ext}")
            break

print("\n=== 无图片的标签示例 (前20个) ===")
for i, name in enumerate(sorted(extra_labels)[:20]):
    print(f"  {name}.txt")

# 检查是否是 oversample 文件导致的
oversample_missing = [m for m in missing_labels if 'oversample' in m]
print(f"\n=== oversample 相关 ===")
print(f"无标签的 oversample 文件: {len(oversample_missing)}")
