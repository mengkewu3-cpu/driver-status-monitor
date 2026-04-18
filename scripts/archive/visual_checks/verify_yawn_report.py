"""验证 yawn_bbox_error_investigation_report.md 中的声明"""
import os

labels_dir = r'E:\GraduationProject\autodl_upload\merged_dataset_v2\labels\train'
images_dir = r'E:\GraduationProject\autodl_upload\merged_dataset_v2\images\train'

# === 声明1: yawn样本总数和来源分布 ===
sources = {}
y_centers = {}
yawn_total = 0
yawn_files_by_src = {}

for fname in os.listdir(labels_dir):
    if not fname.endswith('.txt'):
        continue
    with open(os.path.join(labels_dir, fname)) as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) >= 5 and parts[0] == '6':
                yawn_total += 1
                if fname.startswith('distracted_drive'):
                    src = 'distracted_drive'
                elif fname.startswith('drowsiness'):
                    src = 'drowsiness'
                elif fname.startswith('driver_distraction'):
                    src = 'driver_distraction'
                else:
                    src = 'unknown'
                sources[src] = sources.get(src, 0) + 1
                if src not in y_centers:
                    y_centers[src] = []
                    yawn_files_by_src[src] = []
                y_centers[src].append(float(parts[2]))
                yawn_files_by_src[src].append((fname, line.strip()))

print("=" * 60)
print("声明1验证: yawn(class 6) 样本总数和来源分布")
print("=" * 60)
print(f"报告声称: yawn总数=941")
print(f"实际统计: yawn总数={yawn_total}")
print(f"匹配: {'YES' if yawn_total == 941 else 'NO'}")
print()

report_claims = {'distracted_drive': 279, 'drowsiness': 541, 'driver_distraction': 121}
for src in sorted(sources.keys()):
    avg_y = sum(y_centers[src]) / len(y_centers[src])
    claimed = report_claims.get(src, '?')
    match = 'YES' if sources[src] == claimed else 'NO'
    print(f"  {src}: 实际={sources[src]}, 报告={claimed}, 匹配={match}, avg_y_center={avg_y:.3f}")

# === 声明2: distracted_drive y_center 分布 ===
print()
print("=" * 60)
print("声明2验证: distracted_drive yawn的y_center分布")
print("=" * 60)
dd_y = y_centers.get('distracted_drive', [])
if dd_y:
    below_035 = sum(1 for y in dd_y if y < 0.35)
    between_035_050 = sum(1 for y in dd_y if 0.35 <= y < 0.50)
    above_050 = sum(1 for y in dd_y if y >= 0.50)
    print(f"报告声称: distracted_drive avg y_center=0.286 (眼睛区域)")
    print(f"实际: avg y_center={sum(dd_y)/len(dd_y):.3f}")
    print(f"  y < 0.35 (眼睛/额头): {below_035}/{len(dd_y)} ({below_035/len(dd_y)*100:.1f}%)")
    print(f"  0.35 <= y < 0.50:     {between_035_050}/{len(dd_y)} ({between_035_050/len(dd_y)*100:.1f}%)")
    print(f"  y >= 0.50 (嘴巴):     {above_050}/{len(dd_y)} ({above_050/len(dd_y)*100:.1f}%)")

dr_y = y_centers.get('drowsiness', [])
if dr_y:
    print(f"\n对比 drowsiness: avg y_center={sum(dr_y)/len(dr_y):.3f}")
    below_035 = sum(1 for y in dr_y if y < 0.35)
    above_050 = sum(1 for y in dr_y if y >= 0.50)
    print(f"  y < 0.35 (眼睛/额头): {below_035}/{len(dr_y)} ({below_035/len(dr_y)*100:.1f}%)")
    print(f"  y >= 0.50 (嘴巴):     {above_050}/{len(dr_y)} ({above_050/len(dr_y)*100:.1f}%)")

# === 声明3: 具体抽样文件验证 ===
print()
print("=" * 60)
print("声明3验证: 报告中具体抽样文件是否存在及标注内容")
print("=" * 60)

# distracted_drive samples from report
dd_samples = [
    ("distracted_drive_4A5395C1-E014-4040-A159-8DD7DDD955C7_jpeg.rf.1eTFv8Q5l62J5Z1dxGrj", "6 0.249 0.335 0.195 0.250"),
    ("distracted_drive_0E394893-979F-4F21-9104-6F3175575A97_jpeg.rf.xHATTQQmsvnTqucxvbA4", "6 0.238 0.257 0.195 0.250"),
    ("distracted_drive_A16F690A-1572-40FA-A599-FF9A23FBD8DF_jpeg.rf.p0hKtz9EqxgD8sRmBDVN", "6 0.238 0.257 0.195 0.250"),
]

for base, expected_label in dd_samples:
    label_path = os.path.join(labels_dir, base + '.txt')
    exists = os.path.exists(label_path)
    if exists:
        with open(label_path) as f:
            content = f.read().strip()
        # Check if expected label is in the content
        has_label = expected_label in content
        print(f"  {base[:50]}...")
        print(f"    标签文件存在: YES")
        print(f"    报告声称标注: {expected_label}")
        print(f"    实际标注内容: {content}")
        print(f"    标注匹配: {'YES' if has_label else 'NO'}")
    else:
        print(f"  {base[:50]}...")
        print(f"    标签文件存在: NO")
    
    # Check image
    for ext in ['.jpg', '.png', '.jpeg']:
        img_path = os.path.join(images_dir, base + ext)
        if os.path.exists(img_path):
            print(f"    图片文件存在: YES ({ext})")
            break
    else:
        print(f"    图片文件存在: NO (checked .jpg/.png/.jpeg)")
    print()

# drowsiness samples  
dr_samples = [
    ("drowsiness_16 (96)_png.rf.u2B8HO56djL7B7xYC4Nl", "6 0.520 0.580 0.118 0.158"),
    ("drowsiness_103 (22)_png.rf.Gva8fSfxhxMEcCmyUJvc", "6 0.359 0.599 0.124 0.152"),
    ("drowsiness_41 (23)_png.rf.TZxeWq5ACb3iZ4t0N5Mf", "6 0.663 0.555 0.120 0.177"),
]

for base, expected_label in dr_samples:
    label_path = os.path.join(labels_dir, base + '.txt')
    exists = os.path.exists(label_path)
    if exists:
        with open(label_path) as f:
            content = f.read().strip()
        has_label = expected_label in content
        print(f"  {base[:50]}...")
        print(f"    标签文件存在: YES")
        print(f"    报告声称标注: {expected_label}")
        print(f"    实际标注内容(含yawn行): ", end='')
        for line in content.split('\n'):
            if line.startswith('6 '):
                print(line)
                break
        print(f"    标注匹配: {'YES' if has_label else 'NO'}")
    else:
        print(f"  {base[:50]}...")
        print(f"    标签文件存在: NO")
    
    for ext in ['.jpg', '.png', '.jpeg']:
        img_path = os.path.join(images_dir, base + ext)
        if os.path.exists(img_path):
            print(f"    图片文件存在: YES ({ext})")
            break
    else:
        print(f"    图片文件存在: NO")
    print()

# === 额外验证: distracted_drive 的 y_center 值分布直方图 ===
print("=" * 60)
print("额外验证: distracted_drive yawn y_center 值详细分布")
print("=" * 60)
if dd_y:
    # Show histogram-like distribution
    bins = [(0, 0.2), (0.2, 0.25), (0.25, 0.3), (0.3, 0.35), (0.35, 0.4), (0.4, 0.5), (0.5, 0.6), (0.6, 1.0)]
    for lo, hi in bins:
        count = sum(1 for y in dd_y if lo <= y < hi)
        bar = '#' * count
        print(f"  [{lo:.2f}, {hi:.2f}): {count:4d} {bar}")

print()
print("drowsiness yawn y_center 值详细分布:")
if dr_y:
    for lo, hi in bins:
        count = sum(1 for y in dr_y if lo <= y < hi)
        bar = '#' * min(count, 80)
        print(f"  [{lo:.2f}, {hi:.2f}): {count:4d} {bar}")
