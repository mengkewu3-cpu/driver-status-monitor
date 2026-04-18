"""
AutoDL 云端训练脚本 - YOLOv8-CBAM 7类检测
驾驶员状态监控系统

使用前请先运行: python setup_cbam.py (只需一次)
"""

import os
from ultralytics import YOLO

# ============ 配置 ============
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "merged_dataset_v2", "data.yaml")
MODEL_CONFIG = os.path.join(BASE_DIR, "yolov8_cbam.yaml")
OUTPUT_DIR = "/root/autodl-tmp/training_results"

EPOCHS = 100
IMG_SIZE = 640
BATCH_SIZE = 16
WORKERS = 8
DEVICE = 0

# ============ 主训练函数 ============
def main():
    print("=" * 60)
    print("Driver Status Monitoring - YOLOv8-CBAM Training")
    print("=" * 60)

    # 加载模型
    print(f"\nLoading model: {MODEL_CONFIG}")
    model = YOLO(MODEL_CONFIG)

    # 开始训练
    print(f"\nStarting training...")
    print(f"  Data: {DATA_PATH}")
    print(f"  Epochs: {EPOCHS}")
    print(f"  Image size: {IMG_SIZE}")
    print(f"  Batch size: {BATCH_SIZE}")
    print("=" * 60)

    results = model.train(
        data=DATA_PATH,
        epochs=EPOCHS,
        imgsz=IMG_SIZE,
        batch=BATCH_SIZE,
        workers=WORKERS,
        device=DEVICE,
        project=OUTPUT_DIR,
        name="dms_yolov8_cbam_7class",
        amp=True,
        hsv_h=0.015,
        hsv_s=0.7,
        hsv_v=0.4,
        degrees=10,
        translate=0.1,
        scale=0.5,
        flipud=0.0,
        fliplr=0.5,
        mosaic=1.0,
        mixup=0.1,
        optimizer="AdamW",
        lr0=0.001,
        lrf=0.01,
        momentum=0.937,
        weight_decay=0.0005,
        patience=50,
        save=True,
        save_period=10,
        cache=True,
        # pretrained not used for YAML-built models
        verbose=True,
    )

    print("\n" + "=" * 60)
    print("Training complete!")
    print(f"Results: {results.save_dir}")
    print("=" * 60)

if __name__ == "__main__":
    main()
