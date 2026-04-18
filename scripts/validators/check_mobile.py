import os

# 检查 mobile_detection 原始数据的标签
mobile_images = 'E:/GraduationProject/datasets/roboflow_download/train/images'
mobile_labels = 'E:/GraduationProject/datasets/roboflow_download/train/labels'

print("=== mobile_detection 原始数据 ===")
print(f"图片数: {len(os.listdir(mobile_images))}")
print(f"标签数: {len(os.listdir(mobile_labels))}")

# 抽样检查
print("\n=== 标签文件示例 ===")
label_files = os.listdir(mobile_labels)[:5]
for f in label_files:
    path = os.path.join(mobile_labels, f)
    with open(path, 'r') as file:
        content = file.read().strip()
    print(f"{f}: {content[:80]}")

# 检查 mobile_detection 合并后的标签
merged_labels = 'E:/GraduationProject/datasets/merged_dataset/labels/train'
merged_mobile = [f for f in os.listdir(merged_labels) if 'mobile_detection' in f]
print(f"\n=== 合并后 mobile_detection 标签文件数: {len(merged_mobile)} ===")

# 检查原始 mobile_detection 的类别定义
print("\n=== mobile_detection 原始 data.yaml ===")
data_yaml = 'E:/GraduationProject/datasets/roboflow_download/data.yaml'
if os.path.exists(data_yaml):
    with open(data_yaml, 'r') as f:
        print(f.read())

# 合并脚本的 CLASS_MAPPINGS
print("\n=== merge_datasets.py 中 mobile_detection 的映射 ===")
mappings = {
    "drinking": 3,
    "eating": None,
    "mobile use": 5,
    "smoking": 6,
}
for k, v in mappings.items():
    print(f"  {k}: {v if v else '忽略'}")
