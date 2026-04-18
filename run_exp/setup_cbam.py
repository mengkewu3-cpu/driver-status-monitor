"""
一键注册 CBAM 到 ultralytics parse_model
在 AutoDL 上运行一次即可: python setup_cbam.py

ultralytics 已内置 CBAM 模块（在 conv.py 中），
但 tasks.py 的 parse_model 没有导入它也没有处理它的参数。
本脚本只做两件事：
1. 在 tasks.py 的 import 中添加 CBAM
2. 在 parse_model 中添加 elif 分支正确传递 c1 参数
"""

import sys
import os
import re
import shutil


def find_ultralytics_path():
    try:
        import ultralytics
        print(f"ultralytics 版本: {ultralytics.__version__}")
        return os.path.dirname(ultralytics.__file__)
    except ImportError:
        print("[ERROR] ultralytics not installed")
        sys.exit(1)


def patch_tasks_py(ultralytics_path):
    tasks_path = os.path.join(ultralytics_path, "nn", "tasks.py")

    # 备份
    backup_path = tasks_path + ".bak"
    if not os.path.exists(backup_path):
        shutil.copy2(tasks_path, backup_path)
        print(f"  [BACKUP] tasks.py -> tasks.py.bak")

    with open(tasks_path, "r", encoding="utf-8") as f:
        content = f.read()

    if "CBAM" in content:
        print("  [WARN] tasks.py already contains CBAM")
        print("  如需重新安装，先恢复备份:")
        print(f"    cp {backup_path} {tasks_path}")
        return False

    # ===== 1) 添加 CBAM 到 imports =====
    import_block = "from ultralytics.nn.modules import ("
    if import_block in content:
        content = content.replace(
            import_block,
            import_block + "\n    CBAM,"
        )
        print("  [OK] Added CBAM to imports")
    else:
        print("  [ERROR] Cannot find import block")
        return False

    # ===== 2) 添加 elif CBAM 分支 =====
    # 内置 CBAM 签名: CBAM(c1, kernel_size=7)
    # 需要把 c1 从上一层通道数获取，kernel_size 默认 7
    cbam_elif = (
        "        elif m is CBAM:\n"
        "            c1 = ch[f]\n"
        "            c2 = c1  # CBAM preserves channel count\n"
        "            args = [c1, 7]  # c1, kernel_size=7\n"
    )

    # 找到 parse_model 中的 else 分支
    # 匹配: "        else:\n            c2 = ch[f]\n"
    else_pattern = re.compile(r'\n(        else:\n            c2 = ch\[f\]\n)')
    matches = list(else_pattern.finditer(content))

    if matches:
        match = matches[-1]  # 最后一个匹配（parse_model 中的）
        insert_pos = match.start(1)
        content = content[:insert_pos] + cbam_elif + content[insert_pos:]
        print("  [OK] Added elif CBAM branch")
    else:
        print("  [ERROR] Cannot find parse_model else branch")
        print("  尝试 4空格缩进...")
        else_pattern2 = re.compile(r'\n(    else:\n        c2 = ch\[f\]\n)')
        matches2 = list(else_pattern2.finditer(content))
        if matches2:
            match = matches2[-1]
            insert_pos = match.start(1)
            cbam_elif_4 = cbam_elif.replace("        ", "    ")
            content = content[:insert_pos] + cbam_elif_4 + content[insert_pos:]
            print("  [OK] Added elif CBAM branch (4-space)")
        else:
            print("  [ERROR] Cannot locate else branch, please add manually")
            return False

    with open(tasks_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"  [OK] Saved {tasks_path}")
    return True


def verify():
    # 清除模块缓存
    for mod_name in list(sys.modules.keys()):
        if "ultralytics" in mod_name:
            del sys.modules[mod_name]

    import torch
    try:
        from ultralytics.nn.modules import CBAM
        cbam = CBAM(64, 7)
        x = torch.randn(1, 64, 32, 32)
        y = cbam(x)
        assert y.shape == x.shape
        print(f"  [OK] CBAM test passed: {x.shape} -> {y.shape}")
        return True
    except Exception as e:
        print(f"  [ERROR] Test failed: {e}")
        return False


def main():
    print("=" * 60)
    print("  CBAM parse_model 注册工具 (使用内置CBAM)")
    print("=" * 60)

    path = find_ultralytics_path()
    print(f"路径: {path}\n")

    print("[1/2] 修补 tasks.py...")
    ok = patch_tasks_py(path)

    if ok:
        print("\n[2/2] 验证...")
        ok = verify()

    print("\n" + "=" * 60)
    if ok:
        print("[OK] Done! Run: python train_cbam.py")
    else:
        print("[WARN] Check logs above for issues")
    print("=" * 60)


if __name__ == "__main__":
    main()
