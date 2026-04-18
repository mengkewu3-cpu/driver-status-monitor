# 对比新旧数据集的类别分布

print("=== 旧数据集 (drowsiness_data) - 7类 ===")
old_classes = {
    'awake': 2304,
    'distracted': 760,
    'drowsy': 1547,
    'head_drop': 366,
    'phone': 1801,
    'smoking': 2795,
    'yawn': 527
}
old_total = sum(old_classes.values())
for k, v in old_classes.items():
    print(f"  {k:12}: {v:5} ({100*v/old_total:5.1f}%)")
print(f"  总计: {old_total}")

print("\n=== 新数据集 (balanced_dataset) - 8类 ===")
new_classes = {
    'awake': 12500,
    'distracted': 3690,
    'drowsy': 4184,
    'drinking': 4872,
    'head_drop': 2011,
    'phone': 7105,
    'smoking': 2000,
    'yawn': 2009
}
new_total = sum(new_classes.values())
for k, v in new_classes.items():
    print(f"  {k:12}: {v:5} ({100*v/new_total:5.1f}%)")
print(f"  总计: {new_total}")

print("\n=== 问题分析 ===")
print("\n1. awake 占比变化:")
print(f"   旧: {100*old_classes['awake']/old_total:.1f}% -> 新: {100*new_classes['awake']/new_total:.1f}%")

print("\n2. head_drop 占比变化:")
print(f"   旧: {100*old_classes['head_drop']/old_total:.1f}% -> 新: {100*new_classes['head_drop']/new_total:.1f}%")

print("\n3. 各类别数量增长:")
for k in old_classes:
    if k in new_classes:
        growth = new_classes[k] / old_classes[k]
        print(f"   {k}: {old_classes[k]} -> {new_classes[k]} ({growth:.1f}x)")
