from ultralytics import YOLO

if __name__ == '__main__':
    print("🚀 正在加载扩容后的 YOLOv8-CBAM 模型结构...")
    model = YOLO('yolov8_cbam.yaml')

    print("🔥 终极大炼丹开始！准备迎接火眼金睛...")
    results = model.train(
        # 换成新教材的绝对路径
        data='E:/GraduationProject/datasets/drowsiness_data/data.yaml',
        epochs=100,                 # 提升到 100 轮，让它彻底学透
        imgsz=640,
        batch=16,                   # 如果等会报错 Out of Memory，就把这改小成 8
        workers=0,
        device='0',
        project='runs/train',
        name='driving_final_exp'    # 换个新名字，防止和昨天的小测试混淆
    )
    print("🎉 最终模型训练圆满结束！")