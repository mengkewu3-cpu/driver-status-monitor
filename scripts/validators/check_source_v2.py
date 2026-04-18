import os
from collections import Counter

base = r"e:\GraduationProject\datasets\driver_behaviors_v2\train\labels"
cc = Counter()
empty = 0
for f in os.listdir(base):
    fpath = os.path.join(base, f)
    with open(fpath, "r") as fh:
        lines = [l.strip() for l in fh.readlines() if l.strip()]
    if not lines:
        empty += 1
        continue
    for line in lines:
        cls_id = int(line.split()[0])
        cc[cls_id] += 1

print("driver_behaviors_v2 original class distribution:")
for k, v in sorted(cc.items()):
    print(f"  Class {k}: {v}")
print(f"Total annotations: {sum(cc.values())}")
print(f"Total label files: {len(os.listdir(base))}")
print(f"Empty label files: {empty}")
