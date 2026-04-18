import os
import random

labels_dir = 'E:/GraduationProject/datasets/balanced_dataset/labels/train'
files = os.listdir(labels_dir)

# 随机抽取10个文件，检查标注格式
print("=== 随机抽样检查标注格式 ===\n")

random.seed(42)
samples = random.sample(files, 10)

for f in samples:
    if f.endswith('.txt'):
        path = os.path.join(labels_dir, f)
        with open(path, 'r') as file:
            content = file.read().strip()
            lines = content.split('\n') if content else []
            print(f"文件: {f[:60]}")
            for i, line in enumerate(lines[:3]):  # 只显示前3个标注
                parts = line.split()
                cls = int(parts[0])
                x, y, w, h = [float(p) for p in parts[1:]]
                # 检查坐标是否在合理范围
                valid = all(0 <= v <= 1 for v in [x, y, w, h])
                status = "OK" if valid else "INVALID"
                print(f"  [{i}] class={cls}, x={x:.3f}, y={y:.3f}, w={w:.3f}, h={h:.3f} {status}")
            print()

# 检查是否有异常大的坐标值
print("=== 检查异常坐标 ===\n")
invalid_count = 0
for i, f in enumerate(files[:5000]):
    if f.endswith('.txt'):
        path = os.path.join(labels_dir, f)
        try:
            with open(path, 'r') as file:
                for line in file:
                    parts = line.strip().split()
                    if len(parts) >= 5:
                        coords = [float(p) for p in parts[1:5]]
                        if any(c > 1.5 or c < -0.5 for c in coords):
                            invalid_count += 1
                            if invalid_count <= 5:
                                print(f"  异常: {f}: {line.strip()}")
        except:
            pass

print(f"异常坐标数量(前5000文件): {invalid_count}")
