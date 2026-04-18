"""
AutoDL 云端训练脚本 - YOLOv8m-CBAM 7类驾驶员状态检测

使用步骤:
  1. 上传 autodl_upload/ 到 AutoDL 的 /root/autodl-tmp/
  2. cd /root/autodl-tmp/autodl_upload
  3. pip install ultralytics
  4. python setup_cbam.py      (首次运行, 注册CBAM到ultralytics)
  5. python train_cbam.py      (开始训练)
"""

import os
from ultralytics import YOLO

# ============ 路径配置 ============
# 所有路径基于本脚本所在目录
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "merged_dataset_v2", "data.yaml")
MODEL_CONFIG = os.path.join(BASE_DIR, "yolov8_cbam.yaml")
OUTPUT_DIR = "/root/autodl-tmp/training_results"

# ============ 训练参数 ============
EPOCHS = 100
IMG_SIZE = 640
BATCH_SIZE = 16   # RTX 4090 24GB, YOLOv8m 建议 16 (显存不够可降为 8)
WORKERS = 8
DEVICE = 0        # GPU id


def main():
    print("=" * 60)
    print("  Driver Status Monitoring - YOLOv8m-CBAM Training")
    print("  Classes: 7 (awake, distracted, fatigue, drinking,")
    print("           phone, smoking, yawn)")
    print("=" * 60)

    # 检查文件存在
    for name, path in [("data.yaml", DATA_PATH), ("yolov8_cbam.yaml", MODEL_CONFIG)]:
        if not os.path.exists(path):
            print(f"\n[ERROR] {name} not found: {path}")
            print("Please check file structure.")
            return
        print(f"  [OK] {name}: {path}")

    # ============ 动态修复 data.yaml 路径 ============
    # 彻底解决找不到 valid 验证集图片的报错
    # 强制将 data.yaml 的 path 覆写为服务器上真实的绝对路径
    try:
        import yaml
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            yaml_data = yaml.safe_load(f)
        
        abs_dataset_dir = os.path.dirname(DATA_PATH) 
        # abs_dataset_dir 比如: /root/autodl_upload/merged_dataset_v2
        if yaml_data.get("path") != abs_dataset_dir:
            print(f"\n[INFO] Auto-patching data.yaml path -> {abs_dataset_dir}")
            yaml_data["path"] = abs_dataset_dir
            with open(DATA_PATH, "w", encoding="utf-8") as f:
                yaml.dump(yaml_data, f, allow_unicode=True, sort_keys=False)
            print("  [OK] data.yaml patched successfully.")
    except Exception as e:
        print(f"\n[WARN] Failed to auto-patch data.yaml: {e}")
        
    # 加载自定义模型架构 (从 YAML 构建, 不加载预训练权重)
    print(f"\nBuilding model from: {MODEL_CONFIG}")
    model = YOLO(MODEL_CONFIG, task="detect")

    # 开始训练
    print(f"\nStarting training...")
    print(f"  Data:       {DATA_PATH}")
    print(f"  Epochs:     {EPOCHS}")
    print(f"  Image size: {IMG_SIZE}")
    print(f"  Batch size: {BATCH_SIZE}")
    print(f"  Device:     cuda:{DEVICE}")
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
        # 混合精度训练
        amp=True,
        # 数据增强
        hsv_h=0.015,
        hsv_s=0.7,
        hsv_v=0.4,
        degrees=10,
        translate=0.1,
        scale=0.5,
        flipud=0.0,       # 驾驶场景不翻转
        fliplr=0.5,
        mosaic=1.0,
        mixup=0.1,
        # 优化器
        optimizer="AdamW",
        lr0=0.001,
        lrf=0.01,
        momentum=0.937,
        weight_decay=0.0005,
        # 训练控制
        patience=50,       # 早停
        save=True,
        save_period=10,    # 每10轮保存
        cache=True,        # 缓存图片到内存 (加速训练)
        verbose=True,
    )

    print("\n" + "=" * 60)
    print("Training complete!")
    print(f"Results saved to: {results.save_dir}")
    print("=" * 60)

    # 验证最佳模型
    print("\nValidating best model...")
    best_model = YOLO(f"{results.save_dir}/weights/best.pt")
    metrics = best_model.val(data=DATA_PATH)
    print(f"\nValidation Results:")
    print(f"  mAP50:    {metrics.box.map50:.4f}")
    print(f"  mAP50-95: {metrics.box.map:.4f}")


if __name__ == "__main__":
    main()
