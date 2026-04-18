import os
import glob

base_dir = r"e:\GraduationProject\datasets\merged_dataset_v2"

print(f"=== 深度核查数据集: {base_dir} ===\n")

total_images = 0
total_labels = 0
orphan_images = 0
orphan_labels = 0
invalid_label_lines = 0
out_of_bounds_classes = set()
invalid_coords = 0

for split in ["train", "valid", "test"]:
    img_dir = os.path.join(base_dir, "images", split)
    lbl_dir = os.path.join(base_dir, "labels", split)
    
    if not os.path.exists(img_dir) or not os.path.exists(lbl_dir):
        print(f"警告: 缺少拆分目录 {split}")
        continue
        
    imgs = {os.path.splitext(f)[0]: f for f in os.listdir(img_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp', '.webp'))}
    lbls = {os.path.splitext(f)[0]: f for f in os.listdir(lbl_dir) if f.lower().endswith('.txt')}
    
    img_set = set(imgs.keys())
    lbl_set = set(lbls.keys())
    
    # 查找孤儿
    split_orphan_imgs = img_set - lbl_set
    split_orphan_lbls = lbl_set - img_set
    
    orphan_images += len(split_orphan_imgs)
    orphan_labels += len(split_orphan_lbls)
    total_images += len(imgs)
    total_labels += len(lbls)
    
    print(f"[{split}] 目录: 图片 {len(imgs)} 张, 标签 {len(lbls)} 个")
    if split_orphan_imgs:
        print(f"  ❌ 发现 {len(split_orphan_imgs)} 张图片无标签")
    if split_orphan_lbls:
        print(f"  ❌ 发现 {len(split_orphan_lbls)} 个标签无图片")
        
    # 逐条审查标签合法性
    for stem in img_set.intersection(lbl_set):
        lbl_path = os.path.join(lbl_dir, lbls[stem])
        with open(lbl_path, "r", encoding="utf-8") as f:
            for line_no, line in enumerate(f, 1):
                parts = line.strip().split()
                if not parts:
                    continue
                if len(parts) != 5:
                    invalid_label_lines += 1
                    continue
                try:
                    cls_id = int(parts[0])
                    coords = [float(x) for x in parts[1:]]
                    if cls_id < 0 or cls_id > 6:
                        out_of_bounds_classes.add((stem, cls_id))
                    if any(c < 0.0 or c > 1.0 for c in coords):
                        invalid_coords += 1
                except Exception:
                    invalid_label_lines += 1

print("\n=== 核查总结 ===")
print(f"总计检查了: {total_images} 张图片, {total_labels} 个标签")
print(f"无标签的孤儿图片: {orphan_images} 张")
print(f"无图片的孤儿标签: {orphan_labels} 个")
print(f"格式错误的标签行数: {invalid_label_lines}")
print(f"越界类别的标签（非 0-6）: {len(out_of_bounds_classes)}")
if out_of_bounds_classes:
    print(f"  (涉及的越界类别ID包括: {set(c[1] for c in out_of_bounds_classes)})")
print(f"坐标超出 [0.0, 1.0] 的标签行数: {invalid_coords}")

if orphan_images == 0 and orphan_labels == 0 and invalid_label_lines == 0 and len(out_of_bounds_classes) == 0 and invalid_coords == 0:
    print("\n✅ 数据集物理结构完美，不存在对应错误或格式损毁！")
else:
    print("\n⚠️ 发现上述问题，数据集需要在物理层面进行修复。")
