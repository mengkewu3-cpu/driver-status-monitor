"""
AutoDL 云端训练脚本
驾驶员状态监控系统 - YOLOv8-CBAM 8类检测

使用方法:
    python train_autodl.py

或在 AutoDL 平台直接运行，修改 data 和 model 路径即可
"""

import os
import sys
from pathlib import Path

# ============ 配置区域 - 根据你的云端环境修改 ============

# 数据集路径 (AutoDL 服务器上的路径)
DATA_PATH = "/root/data.yaml"

# 使用标准 YOLOv8（CBAM 需要自定义实现，先用标准版）
MODEL_PATH = "yolov8n.pt"  # 轻量级，训练快

# 训练输出目录
OUTPUT_DIR = "/root/training_results"

# ============ 训练参数 ============
EPOCHS = 100
IMG_SIZE = 640
BATCH_SIZE = 32  # RTX 4090 24GB 显存，32GB 可用更大 batch
WORKERS = 8
DEVICE = 0  # GPU id

# ============ 以下代码一般不需要修改 ============

def main():
    from ultralytics import YOLO

    print("=" * 60)
    print("Driver Status Monitoring - AutoDL Training")
    print("Model: YOLOv8n (8 classes)")
    print("=" * 60)

    # 加载模型 - 使用标准 YOLOv8
    print(f"\nLoading model: {MODEL_PATH}")
    model = YOLO(MODEL_PATH)

    # 如果有预训练权重，可以加载（可选）
    # model = YOLO(PRETRAIN_WEIGHTS)
    # 加载预训练权重时需要重新构建模型：
    # from ultralytics.nn.tasks import DetectionModel
    # model = DetectionModel(MODEL_CONFIG)
    # model.load(PRETRAIN_WEIGHTS)

    # 开始训练
    print(f"\nStarting training...")
    print(f"  Data: {DATA_PATH}")
    print(f"  Epochs: {EPOCHS}")
    print(f"  Image size: {IMG_SIZE}")
    print(f"  Batch size: {BATCH_SIZE}")
    print(f"  Device: cuda:{DEVICE}")
    print("=" * 60)

    results = model.train(
        data=DATA_PATH,
        epochs=EPOCHS,
        imgsz=IMG_SIZE,
        batch=BATCH_SIZE,
        workers=WORKERS,
        device=DEVICE,
        project=OUTPUT_DIR,
        name="dms_yolov8_cbam_8class",
        # 混合精度训练，加速 + 省显存
        amp=True,
        # 数据增强
        hsv_h=0.015,      # 色调
        hsv_s=0.7,        # 饱和度
        hsv_v=0.4,        # 亮度
        degrees=10,       # 旋转
        translate=0.1,    # 平移
        scale=0.5,        # 缩放
        flipud=0.0,       # 上下翻转（驾驶场景不适合）
        fliplr=0.5,       # 左右翻转
        mosaic=1.0,       # 马赛克增强
        mixup=0.1,        # mixup 增强
        # 优化器设置
        optimizer="AdamW",
        lr0=0.001,        # 初始学习率
        lrf=0.01,         # 最终学习率 = lr0 * lrf
        momentum=0.937,
        weight_decay=0.0005,
        # 其他
        patience=50,      # 早停
        save=True,        # 保存模型
        save_period=10,    # 每10轮保存
        cache=True,       # 缓存图片（加速训练）
        pretrained=True,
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
    print(f"  mAP50: {metrics.box.map50:.4f}")
    print(f"  mAP50-95: {metrics.box.map:.4f}")

if __name__ == "__main__":
    main()
