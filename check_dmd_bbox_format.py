"""深度解析 DMD 标注 JSON — 确定 bbox 格式"""
import json

path = r"E:\GraduationProject\tests\dmd\gA\2\s1\gA_2_s1_2019-03-08T10;01;44+01;00_rgb_ann_distraction.json"
with open(path, "r") as f:
    data = json.load(f)

root = data.get("openlabel", data)
frames = root["frames"]

# 1. 查看前 10 帧的结构
print("=== FRAME STRUCTURE (first 10) ===")
for fid in sorted(frames.keys(), key=lambda x: int(x))[:10]:
    fdata = frames[fid]
    print(f"Frame {fid}: keys={list(fdata.keys())}")
    if "objects" in fdata:
        for oid, od in fdata["objects"].items():
            print(f"  object {oid}: {json.dumps(od)[:400]}")
    if "actions" in fdata:
        for aid, ad in list(fdata["actions"].items())[:2]:
            print(f"  action {aid}: {json.dumps(ad)[:300]}")

# 2. 查找所有含 bottle (object 1) 的帧
print("\n=== BOTTLE OBJECT IN FRAMES ===")
bottle_count = 0
for fid in sorted(frames.keys(), key=lambda x: int(x)):
    fdata = frames[fid]
    if "objects" in fdata and "1" in fdata["objects"]:
        od = fdata["objects"]["1"]
        print(f"Frame {fid}: {json.dumps(od)[:500]}")
        bottle_count += 1
        if bottle_count >= 5:
            break

if bottle_count == 0:
    print("  No bottle object found in any frame!")

# 3. 全局搜索 bbox / val 关键字
print("\n=== GLOBAL SEARCH FOR 'bbox' IN FRAME DATA ===")
bbox_count = 0
for fid in sorted(frames.keys(), key=lambda x: int(x)):
    fdata = frames[fid]
    raw = json.dumps(fdata)
    if "bbox" in raw or "\"val\"" in raw:
        print(f"Frame {fid}: contains bbox/val keyword")
        print(f"  Content: {raw[:500]}")
        bbox_count += 1
        if bbox_count >= 5:
            break

if bbox_count == 0:
    print("  No bbox/val found in ANY frame!")
    
# 4. Check object 1 (bottle) definition
print("\n=== OBJECT DEFINITIONS ===")
for uid, obj in root["objects"].items():
    print(f"Object {uid}:")
    print(f"  {json.dumps(obj, indent=2)[:600]}")

# 5. Face camera resolution
print("\n=== FACE CAMERA INFO ===")
fc = root["streams"].get("face_camera", {})
sp = fc.get("stream_properties", {})
ip = sp.get("intrinsics_pinhole", {})
print(f"  width_px: {ip.get('width_px', '?')}")
print(f"  height_px: {ip.get('height_px', '?')}")
print(f"  total_frames: {sp.get('total_frames', '?')}")

# 6. All action types
print("\n=== ALL ACTION TYPES ===")
for uid, act in root["actions"].items():
    print(f"  Action {uid}: type={act.get('type', '?')}")
