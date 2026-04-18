from pathlib import Path
from collections import Counter

# Source drowsiness dataset labels
labels_dir = Path(r"e:\GraduationProject\datasets\drowsiness\train\labels")
src_classes = Counter()

for f in labels_dir.glob("*.txt"):
    with open(f) as fh:
        for line in fh:
            parts = line.strip().split()
            if len(parts) >= 5:
                cid = int(parts[0])
                src_classes[cid] += 1

SRC_NAMES = {0: "Eyes_closed", 1: "Eyes_open", 2: "Normal_face", 3: "Talking", 4: "Yawning"}
print("Source drowsiness label distribution:")
for cid in sorted(src_classes.keys()):
    name = SRC_NAMES.get(cid, "UNKNOWN")
    print(f"  {cid} ({name}): {src_classes[cid]}")

print("\n--- Expected CORRECT mapping ---")
CORRECT = {0: "2 (fatigue)", 1: "0 (awake)", 2: "None (IGNORED)", 3: "1 (distracted)", 4: "6 (yawn)"}
for cid in sorted(src_classes.keys()):
    print(f"  src ID {cid} ({SRC_NAMES.get(cid)}) -> target {CORRECT.get(cid)}: {src_classes[cid]} labels")

print("\n--- What was in the OLD BUGGY mapping ---")
# Old order: Eyes_closed, Yawning, Eyes_open, Talking, Normal_face
BUGGY = {0: "2 (fatigue)", 1: "6 (yawn) ← WRONG! was Eyes_open", 2: "0 (awake) ← WRONG! was Normal_face", 3: "1 (distracted)", 4: "None (IGNORED) ← WRONG! lost real Yawning"}
for cid in sorted(src_classes.keys()):
    print(f"  src ID {cid} ({SRC_NAMES.get(cid)}) -> BUGGY target {BUGGY.get(cid)}: {src_classes[cid]} labels")
