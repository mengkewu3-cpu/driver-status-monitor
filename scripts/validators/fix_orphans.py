"""
修复 merged_dataset_v2：删除没有对应标签的孤儿图片
"""
import os

base = r"e:\GraduationProject\datasets\merged_dataset_v2"
total_deleted = 0

for split in ["train", "valid", "test"]:
    img_dir = os.path.join(base, "images", split)
    lbl_dir = os.path.join(base, "labels", split)
    
    lbl_stems = {os.path.splitext(f)[0] for f in os.listdir(lbl_dir)}
    deleted = 0
    
    for img_file in os.listdir(img_dir):
        stem = os.path.splitext(img_file)[0]
        if stem not in lbl_stems:
            os.remove(os.path.join(img_dir, img_file))
            deleted += 1
    
    img_after = len(os.listdir(img_dir))
    lbl_count = len(os.listdir(lbl_dir))
    print(f"{split}: deleted {deleted} orphans, now images={img_after}, labels={lbl_count}, match={'YES' if img_after == lbl_count else 'NO'}")
    total_deleted += deleted

print(f"\nTotal deleted: {total_deleted}")
