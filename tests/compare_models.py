"""对比 exp2 vs exp3 模型�?smoking 图片上的检测能�?""
import os, sys, glob
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "backend"))

from ultralytics import YOLO

exp2_path = r"E:\GraduationProject\ultralytics\runs\detect\runs\train\driving_final_exp2\weights\best.pt"
exp3_path = r"E:\GraduationProject\ultralytics\runs\detect\runs\train\driving_final_exp3\weights\best.pt"

model2 = YOLO(exp2_path)
model3 = YOLO(exp3_path)

print(f"exp2 classes: {model2.names}")
print(f"exp3 classes: {model3.names}")

# �?smoking 标注的图�?dataset_base = r"E:\GraduationProject\datasets\drowsiness_data"
smoking_imgs = []
for split in ["valid", "test"]:
    label_dir = os.path.join(dataset_base, split, "labels")
    img_dir = os.path.join(dataset_base, split, "images")
    if not os.path.isdir(label_dir):
        continue
    for lbl in glob.glob(os.path.join(label_dir, "*.txt")):
        with open(lbl, "r") as f:
            for line in f:
                if line.strip().startswith("5 "):
                    basename = os.path.splitext(os.path.basename(lbl))[0]
                    img_path = os.path.join(img_dir, basename + ".jpg")
                    if os.path.exists(img_path):
                        smoking_imgs.append(img_path)
                    break

# 也加�?train 中的 frame_0045.jpg
train_img = r"E:\GraduationProject\datasets\drowsiness_data\driving_behavior\images\train\frame_0045.jpg"
if os.path.exists(train_img):
    smoking_imgs.insert(0, train_img)

# 对比两个模型
test_imgs = smoking_imgs[:10]
print(f"\nTesting {len(test_imgs)} images...")

for img_path in test_imgs:
    r2 = model2(img_path, conf=0.25, iou=0.5, verbose=False)
    r3 = model3(img_path, conf=0.25, iou=0.5, verbose=False)
    
    def parse(results):
        out = []
        for r in results:
            if r.boxes is not None:
                for box in r.boxes:
                    cls_id = int(box.cls[0])
                    conf = float(box.conf[0])
                    name = results[0].names[cls_id]
                    out.append(f"{name}({conf:.2f})")
        return out if out else ["NONE"]
    
    hits2 = parse(r2)
    hits3 = parse(r3)
    print(f"\n{os.path.basename(img_path)}:")
    print(f"  exp2: {', '.join(hits2)}")
    print(f"  exp3: {', '.join(hits3)}")

print("\nDone.")
