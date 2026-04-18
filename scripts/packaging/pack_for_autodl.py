"""
打包 AutoDL 上传文件到 autodl_upload/ 目录
运行: python pack_for_autodl.py
"""

import os
import shutil

BASE = r"e:\GraduationProject"
OUT = os.path.join(BASE, "autodl_upload")

# 清理旧目录 (仅清理脚本和yaml，不重复复制数据集)
for f in ["train_cbam.py", "setup_cbam.py", "yolov8_cbam.yaml", "README_AUTODL.md"]:
    p = os.path.join(OUT, f)
    if os.path.exists(p):
        os.remove(p)

os.makedirs(OUT, exist_ok=True)

# 1. 复制训练脚本
shutil.copy2(os.path.join(BASE, "run_exp", "train_cbam.py"), OUT)
print("[1/4] train_cbam.py")

# 2. 复制 CBAM 注册脚本
shutil.copy2(os.path.join(BASE, "run_exp", "setup_cbam.py"), OUT)
print("[2/4] setup_cbam.py")

# 3. 复制模型配置
shutil.copy2(os.path.join(BASE, "backend", "yolov8_cbam.yaml"), OUT)
print("[3/4] yolov8_cbam.yaml")

# 4. 数据集 (总是重新复制，确保最新)
ds_src = os.path.join(BASE, "datasets", "merged_dataset_v2")
ds_dst = os.path.join(OUT, "merged_dataset_v2")
if os.path.exists(ds_dst):
    print("[4/4] Removing old merged_dataset_v2 ...")
    shutil.rmtree(ds_dst)
print("[4/4] Copying merged_dataset_v2 ... (this may take a while)")
shutil.copytree(ds_src, ds_dst)
# 验证数据集完整性
for split in ["train", "valid", "test"]:
    ic = len(os.listdir(os.path.join(ds_dst, "images", split)))
    lc = len(os.listdir(os.path.join(ds_dst, "labels", split)))
    print(f"  {split}: images={ic}, labels={lc}")
print("  Done!")

# 打印结构
print("\n" + "=" * 50)
print("autodl_upload/ contents:")
print("=" * 50)
for item in sorted(os.listdir(OUT)):
    path = os.path.join(OUT, item)
    if os.path.isdir(path):
        print(f"  {item}/")
    else:
        size = os.path.getsize(path)
        print(f"  {item} ({size:,} bytes)")

print("\n" + "=" * 50)
print("Upload this folder to AutoDL: /root/autodl-tmp/autodl_upload/")
print("Then run:")
print("  cd /root/autodl-tmp/autodl_upload")
print("  pip install ultralytics")
print("  python setup_cbam.py")
print("  python train_cbam.py")
print("=" * 50)
