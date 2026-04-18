"""可视化 yawn 样本，画出 bbox 位置，保存到文件"""
import os
from PIL import Image, ImageDraw, ImageFont

images_dir = r'E:\GraduationProject\autodl_upload\merged_dataset_v2\images\train'
labels_dir = r'E:\GraduationProject\autodl_upload\merged_dataset_v2\labels\train'
output_dir = r'E:\GraduationProject\yawn_visual_check'
os.makedirs(output_dir, exist_ok=True)

# distracted_drive 样本
dd_samples = [
    "distracted_drive_4A5395C1-E014-4040-A159-8DD7DDD955C7_jpeg.rf.1eTFv8Q5l62J5Z1dxGrj",
    "distracted_drive_0E394893-979F-4F21-9104-6F3175575A97_jpeg.rf.xHATTQQmsvnTqucxvbA4",
    "distracted_drive_A16F690A-1572-40FA-A599-FF9A23FBD8DF_jpeg.rf.p0hKtz9EqxgD8sRmBDVN",
]

# drowsiness 样本 (对照组)
dr_samples = [
    "drowsiness_16 (96)_png.rf.u2B8HO56djL7B7xYC4Nl",
    "drowsiness_103 (22)_png.rf.Gva8fSfxhxMEcCmyUJvc",
    "drowsiness_41 (23)_png.rf.TZxeWq5ACb3iZ4t0N5Mf",
]

def draw_yawn_bbox(image_path, label_path, output_path, title):
    img = Image.open(image_path)
    draw = ImageDraw.Draw(img)
    w, h = img.size
    
    with open(label_path) as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) >= 5:
                cls = int(parts[0])
                xc, yc, bw, bh = [float(x) for x in parts[1:5]]
                
                x1 = int((xc - bw/2) * w)
                y1 = int((yc - bh/2) * h)
                x2 = int((xc + bw/2) * w)
                y2 = int((yc + bh/2) * h)
                
                if cls == 6:  # yawn
                    color = 'red'
                    label = f'yawn (y={yc:.3f})'
                else:
                    color = 'green'
                    label = f'cls{cls}'
                
                draw.rectangle([x1, y1, x2, y2], outline=color, width=3)
                draw.text((x1, y1-15), label, fill=color)
    
    # Add title
    draw.text((10, 10), title, fill='yellow')
    img.save(output_path)
    print(f"Saved: {output_path}")

for i, base in enumerate(dd_samples):
    for ext in ['.jpg', '.png', '.jpeg']:
        img_path = os.path.join(images_dir, base + ext)
        if os.path.exists(img_path):
            label_path = os.path.join(labels_dir, base + '.txt')
            out_path = os.path.join(output_dir, f'dd_sample_{i+1}.jpg')
            draw_yawn_bbox(img_path, label_path, out_path, f'distracted_drive sample {i+1}')
            break

for i, base in enumerate(dr_samples):
    for ext in ['.jpg', '.png', '.jpeg']:
        img_path = os.path.join(images_dir, base + ext)
        if os.path.exists(img_path):
            label_path = os.path.join(labels_dir, base + '.txt')
            out_path = os.path.join(output_dir, f'dr_sample_{i+1}.jpg')
            draw_yawn_bbox(img_path, label_path, out_path, f'drowsiness sample {i+1}')
            break

print("\nDone! Check yawn_visual_check/ folder for results.")
