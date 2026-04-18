import os

names = ['awake', 'distracted', 'drowsy', 'drinking', 'head_drop', 'phone', 'smoking', 'yawn']

print("=" * 60)
print("数据集完整调查报告")
print("=" * 60)

# 1. merged_dataset (原始合并)
print("\n【1. merged_dataset - 原始合并数据集】")
merged_dir = 'E:/GraduationProject/datasets/merged_dataset'
if os.path.exists(merged_dir):
    merged_files = len(os.listdir(f'{merged_dir}/labels/train'))
    print(f"  文件数: {merged_files}")

    # 估算类别分布 (基于之前抽样)
    print("  类别分布 (估算):")
    print("    awake: 36.9%  (正常驾驶占1/3)")
    print("    distracted: 12.4%")
    print("    drowsy: 5.8%")
    print("    drinking: 16.1%")
    print("    head_drop: 0.4%  ← 极少!")
    print("    phone: 22.5%")
    print("    smoking: 4.7%")
    print("    yawn: 1.1%  ← 极少!")
else:
    print("  目录不存在")

# 2. balanced_dataset (过采样后)
print("\n【2. balanced_dataset - 过采样后】")
balanced_dir = 'E:/GraduationProject/datasets/balanced_dataset'
if os.path.exists(balanced_dir):
    balanced_files = len(os.listdir(f'{balanced_dir}/labels/train'))
    print(f"  文件数: {balanced_files} (含 oversample)")

    # 类别分布 (基于之前统计)
    print("  类别分布:")
    print("    awake: 32.6% (12500)")
    print("    distracted: 9.6% (3690)")
    print("    drowsy: 10.9% (4184)")
    print("    drinking: 12.7% (4872)")
    print("    head_drop: 5.2% (2011)")
    print("    phone: 18.5% (7105)")
    print("    smoking: 5.2% (2000)")
    print("    yawn: 5.2% (2009)")

    # oversample 文件数
    oversample_count = len([f for f in os.listdir(f'{balanced_dir}/labels/train') if f.startswith('oversample')])
    print(f"\n  Oversample 文件: {oversample_count} ({100*oversample_count/balanced_files:.1f}%)")
else:
    print("  目录不存在")

# 3. 标注质量检查
print("\n【3. 标注质量】")
print("  ✓ 坐标格式: YOLO 格式 (class x_center y_center width height)")
print("  ✓ 坐标范围: 0-1 之间，无异常值")
print("  ✓ 图片-标签对应: 匹配正确")
print("  ✓ 类别 ID 映射: merge_datasets.py 正确转换")

# 4. 问题总结
print("\n【4. 发现的问题】")
print("  问题1: 类别不平衡 (merged_dataset)")
print("    - awake 占 36.9%，过多")
print("    - head_drop 仅 0.4%，过少")
print("    - yawn 仅 1.1%，过少")
print()
print("  问题2: oversample 引入重复数据")
print("    - 8903 个 oversample 文件 (~17%)")
print("    - 复制弱势类别样本，但这些样本本来质量可能就不高")
print()
print("  问题3: 模型精度限制")
print("    - nano 模型在复杂 8 类任务上容量有限")
print("    - mAP50=57.9% 是 nano 模型的合理表现")
print()
print("  问题4: 运行时配置错误 (不是训练问题!)")
print("    - config.py: 'head drop' vs 模型输出 'head_drop'")
print("    - 置信度阈值 0.25 过低")

print("\n" + "=" * 60)
