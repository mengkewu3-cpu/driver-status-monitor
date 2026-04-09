"""解析 DMD 标注 JSON，提取 action 类型定义和分布"""
import json, os

json_path = r"E:\GraduationProject\AiTest\dmd\gA\2\s1\gA_2_s1_2019-03-08T10;01;44+01;00_rgb_ann_distraction.json"

with open(json_path, 'r') as f:
    data = json.load(f)

openlabel = data["openlabel"]

# 提取 actions 定义
if "actions" in openlabel:
    print("=== Actions 定义 ===")
    for aid, ainfo in openlabel["actions"].items():
        print(f"  Action ID {aid}: {ainfo}")

# 提取 objects 定义  
if "objects" in openlabel:
    print("\n=== Objects 定义 ===")
    for oid, oinfo in openlabel["objects"].items():
        print(f"  Object ID {oid}: {oinfo}")

# 提取 contexts 定义
if "contexts" in openlabel:
    print("\n=== Contexts 定义 ===")
    for cid, cinfo in openlabel["contexts"].items():
        print(f"  Context ID {cid}: {cinfo}")

# 统计每个 action ID 出现在多少帧
action_counts = {}
frames = openlabel.get("frames", {})
print(f"\n=== 总帧数: {len(frames)} ===")

for fid, fdata in frames.items():
    for aid in fdata.get("actions", {}).keys():
        action_counts[aid] = action_counts.get(aid, 0) + 1

print("\n=== Action ID 出现帧数 ===")
for aid, count in sorted(action_counts.items(), key=lambda x: int(x[0])):
    print(f"  Action {aid}: {count} frames")

print("\nDone.")
