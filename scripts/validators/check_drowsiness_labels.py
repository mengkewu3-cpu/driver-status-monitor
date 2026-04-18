from pathlib import Path
from collections import Counter

labels_dir = Path(r"e:\GraduationProject\autodl_upload\merged_dataset_v2\labels\train")
all_drowsiness_classes = Counter()

for f in labels_dir.glob("drowsiness_*.txt"):
    with open(f) as fh:
        for line in fh:
            parts = line.strip().split()
            if parts:
                cid = int(parts[0])
                all_drowsiness_classes[cid] += 1

TARGET = {0: "awake", 1: "distracted", 2: "fatigue", 3: "drinking", 4: "phone", 5: "smoking", 6: "yawn"}
print("Distribution in autodl_upload drowsiness_* label files:")
for cid in sorted(all_drowsiness_classes.keys()):
    name = TARGET.get(cid, "UNKNOWN")
    print(f"  {cid} ({name}): {all_drowsiness_classes[cid]}")
