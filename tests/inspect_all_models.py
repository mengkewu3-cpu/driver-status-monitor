"""提取所有训练实验的关键参数"""
import os, yaml

base = r"E:\GraduationProject\ultralytics\runs\detect\runs\train"
exps = ["driving_cbam_exp", "driving_final_exp", "driving_final_exp2", "driving_final_exp3"]

for exp in exps:
    args_file = os.path.join(base, exp, "args.yaml")
    results_file = os.path.join(base, exp, "results.csv")
    
    print(f"\n{'='*60}")
    print(f"实验: {exp}")
    print(f"{'='*60}")
    
    if os.path.exists(args_file):
        with open(args_file, 'r', encoding='utf-8') as f:
            args = yaml.safe_load(f)
        print(f"  model:   {args.get('model', '?')}")
        print(f"  data:    {args.get('data', '?')}")
        print(f"  epochs:  {args.get('epochs', '?')}")
        print(f"  batch:   {args.get('batch', '?')}")
        print(f"  imgsz:   {args.get('imgsz', '?')}")
        print(f"  device:  {args.get('device', '?')}")
        print(f"  resume:  {args.get('resume', False)}")
        print(f"  pretrained: {args.get('pretrained', '?')}")
    else:
        print("  args.yaml NOT FOUND")
    
    # 读取最后一行 results.csv 获取最终指标
    if os.path.exists(results_file):
        with open(results_file, 'r') as f:
            lines = f.readlines()
        if len(lines) >= 2:
            header = lines[0].strip().split(',')
            last = lines[-1].strip().split(',')
            actual_epochs = len(lines) - 1
            
            # 找关键指标列
            metrics = {}
            for col in ['metrics/precision(B)', 'metrics/recall(B)', 'metrics/mAP50(B)', 'metrics/mAP50-95(B)']:
                if col in header:
                    idx = header.index(col)
                    metrics[col] = last[idx].strip()
            
            print(f"  实际训练轮次: {actual_epochs}")
            for k, v in metrics.items():
                print(f"  {k}: {v}")
    
    # 检查权重文件大小
    best_pt = os.path.join(base, exp, "weights", "best.pt")
    if os.path.exists(best_pt):
        size_mb = os.path.getsize(best_pt) / 1024 / 1024
        print(f"  best.pt 大小: {size_mb:.1f} MB")

    # 用模型看类别
    from ultralytics import YOLO
    if os.path.exists(best_pt):
        m = YOLO(best_pt)
        print(f"  类别: {m.names}")

print("\nDone.")
