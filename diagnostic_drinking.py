import os
from ultralytics import YOLO

def main():
    labels_dir = "autodl_upload/merged_dataset_v2/labels/test/"
    images_dir = "autodl_upload/merged_dataset_v2/images/test/"

    drinking_images = []
    for file in os.listdir(labels_dir):
        if file.endswith(".txt"):
            with open(os.path.join(labels_dir, file), "r") as f:
                for line in f:
                    if line.startswith("3 "):
                        img_name = file.replace(".txt", ".jpg")
                        if os.path.exists(os.path.join(images_dir, img_name)):
                            drinking_images.append(os.path.join(images_dir, img_name))
                        else:
                            png_name = file.replace(".txt", ".png")
                            if os.path.exists(os.path.join(images_dir, png_name)):
                                drinking_images.append(os.path.join(images_dir, png_name))
                        break
        if len(drinking_images) >= 20:
            break

    print(f"找到 {len(drinking_images)} 张饮用动作图片进行诊断...")

    if not drinking_images:
        print("未找到测试图片！")
        return

    model = YOLO("backend/dms_yolov8_cbam_7class2/weights/best.pt")

    results = model.predict(drinking_images, conf=0.01, save=False, verbose=False)

    print("\n--- 诊断结果 ---")
    for r in results:
        found_drinking = False
        max_conf = 0
        filename = os.path.basename(r.path)
        
        for box in r.boxes:
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            cls_name = r.names[cls_id]
            
            if cls_name == "drinking":
                found_drinking = True
                if conf > max_conf:
                    max_conf = conf
                    
        if found_drinking:
            if max_conf >= 0.55:
                status = "✅ 大于0.55 (可被正确检测)"
            elif max_conf >= 0.35:
                status = "⚠️ 0.35~0.55之间 (被过滤了，降阈值有效)"
            else:
                status = "❌ 小于0.35 (特征能力不足)"
            print(f"[{filename}] drinking conf = {max_conf:.3f} | {status}")
        else:
            print(f"[{filename}] ❌ 未检出任何 drinking bbox (即使放宽到 conf=0.01)")

if __name__ == '__main__':
    main()
