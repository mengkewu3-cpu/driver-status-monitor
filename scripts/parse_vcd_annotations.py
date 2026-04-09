"""
DMD 数据集 VCD 标注解析脚本
============================
功能：
  1. 解析 DMD 数据集中的 VCD (OpenLABEL) JSON 标注文件
  2. 提取疲劳相关标注（打哈欠、微睡眠、嗜睡）和分心相关标注
  3. 输出每种行为对应的帧号范围
  4. 生成 target_frames.json 供 chouzhen.py 使用（只抽取有意义的帧）

使用方法：
  1. 修改下面的 DMD_ROOT 为你实际的 DMD 数据集路径
  2. 运行: python VCDjiexi.py
  3. 查看控制台输出的统计信息
  4. 生成的 target_frames.json 可被 chouzhen.py 读取

VCD 标注结构说明（OpenLABEL 格式）：
  DMD 的标注文件遵循 ASAM OpenLABEL 标准，核心结构：
  {
    "openlabel": {
      "metadata": {...},
      "actions": {
        "0": {
          "name": "yawning/no_hand",
          "type": "yawning",
          "frame_intervals": [
            {"frame_start": 100, "frame_end": 200}
          ]
        },
        ...
      },
      "objects": {...},
      "frames": {...}
    }
  }

  疲劳标注的 4 个 Level：
    Level 0: 遮挡（Occlusion）
    Level 1: 眼睛状态（Eyes open/closed）
    Level 2: 眨眼（Blinks）
    Level 3: 打哈欠（Yawning with/without hand）
"""

import os
import sys
import json
import glob
from typing import Dict, List, Tuple, Set
from collections import defaultdict


# ========================== 配置区域 ==========================

# DMD 数据集根目录（和 chouzhen.py 保持一致）
DMD_ROOT = r"E:\GraduationProject\dmd_data\dmd"

# 输出的目标帧文件（供 chouzhen.py 使用）
OUTPUT_TARGET_FRAMES = r"E:\GraduationProject\target_frames.json"

# 输出的统计报告
OUTPUT_REPORT = r"E:\GraduationProject\dmd_annotation_report.txt"

# 你需要提取的行为关键词（不区分大小写）
# 这些关键词会匹配 VCD 中 action 的 name 或 type 字段
TARGET_ACTIONS = {
    # 疲劳相关 → 对应你模型的 "drowsy", "yawn", "head_drop"
    "yawn": ["yawning", "yawn"],
    "drowsy": ["drowsy", "drowsiness", "sleepy", "microsleep", "fatigue", "eyes_state/close"],
    "head_drop": ["head_drop", "nodding", "nod"],

    # 分心相关 → 对应你模型的 "phone", "distracted"
    "phone": ["phone", "calling", "talking_phone", "texting"],
    "distracted": ["distracted", "drinking", "reaching", "radio", "hair", "makeup", "passenger"],
}

# 帧抽样策略: 从每个行为片段中抽取多少帧
# "all" = 全部帧, 数字 = 最多抽取的帧数（从片段中均匀采样）
SAMPLE_PER_SEGMENT = 20  # 每个行为片段最多抽 20 帧

# ========================== 配置结束 ==========================


def find_vcd_files(root_dir: str) -> List[str]:
    """
    递归搜索 DMD 目录中的 VCD 标注文件（JSON）

    Returns:
        JSON 文件路径列表
    """
    json_files = []

    for dirpath, dirnames, filenames in os.walk(root_dir):
        for filename in filenames:
            if filename.endswith('.json'):
                filepath = os.path.join(dirpath, filename)
                json_files.append(filepath)

    return json_files


def is_vcd_file(data: dict) -> bool:
    """检查 JSON 是否为 VCD/OpenLABEL 格式"""
    # OpenLABEL 格式
    if "openlabel" in data:
        return True
    # 旧版 VCD 格式
    if "vcd" in data:
        return True
    return False


def get_vcd_root(data: dict) -> dict:
    """获取 VCD 数据的根节点（兼容 OpenLABEL 和旧版 VCD）"""
    if "openlabel" in data:
        return data["openlabel"]
    if "vcd" in data:
        return data["vcd"]
    return data


def parse_actions(vcd_root: dict) -> List[Dict]:
    """
    从 VCD 根节点中解析 actions

    Returns:
        list of {
            "id": str,
            "name": str,
            "type": str,
            "frame_intervals": [(start, end), ...]
        }
    """
    actions = []

    # 尝试从 actions 字段获取
    raw_actions = vcd_root.get("actions", {})

    for action_id, action_data in raw_actions.items():
        name = action_data.get("name", "")
        action_type = action_data.get("type", "")

        # 解析帧区间
        frame_intervals = []
        raw_intervals = action_data.get("frame_intervals", [])

        for interval in raw_intervals:
            if isinstance(interval, dict):
                start = interval.get("frame_start", interval.get("start", 0))
                end = interval.get("frame_end", interval.get("end", 0))
            elif isinstance(interval, (list, tuple)) and len(interval) >= 2:
                start, end = interval[0], interval[1]
            else:
                continue

            frame_intervals.append((int(start), int(end)))

        actions.append({
            "id": str(action_id),
            "name": name,
            "type": action_type,
            "frame_intervals": frame_intervals
        })

    # 也尝试从 frames 字段中提取行为标注
    # 有些 VCD 文件把标注放在 frames 里面
    raw_frames = vcd_root.get("frames", {})
    frame_actions = defaultdict(lambda: defaultdict(list))

    for frame_id, frame_data in raw_frames.items():
        frame_num = int(frame_id)

        # 检查 frame 里的 actions
        if "actions" in frame_data:
            for act_id, act_data in frame_data["actions"].items():
                act_name = ""
                act_type = ""

                # 从 action_data 中提取信息
                if "action_data" in act_data:
                    for data_item in act_data.get("action_data", {}).values():
                        if isinstance(data_item, list):
                            for item in data_item:
                                if isinstance(item, dict):
                                    act_name = item.get("name", act_name)
                                    if "val" in item:
                                        act_type = str(item["val"])

                key = f"frame_{act_id}_{act_name}"
                frame_actions[key]["name"] = act_name
                frame_actions[key]["type"] = act_type
                frame_actions[key]["frames"].append(frame_num)

    # 将逐帧标注转换为帧区间
    for key, data in frame_actions.items():
        frames = sorted(data["frames"])
        if not frames:
            continue

        # 将连续帧合并为区间
        intervals = []
        start = frames[0]
        prev = frames[0]

        for f in frames[1:]:
            if f - prev > 5:  # 允许最多 5 帧的间隔
                intervals.append((start, prev))
                start = f
            prev = f
        intervals.append((start, prev))

        actions.append({
            "id": key,
            "name": data["name"],
            "type": data["type"],
            "frame_intervals": intervals
        })

    return actions


def match_action(action: Dict, target_actions: Dict) -> str:
    """
    将 VCD action 匹配到你模型的类别

    Args:
        action: 解析出的 action
        target_actions: 目标行为关键词映射

    Returns:
        匹配到的类别名（如 "yawn"），未匹配返回 ""
    """
    name_lower = action["name"].lower().replace(" ", "_").replace("-", "_")
    type_lower = action["type"].lower().replace(" ", "_").replace("-", "_")

    combined = f"{name_lower} {type_lower}"

    for category, keywords in target_actions.items():
        for keyword in keywords:
            if keyword.lower() in combined:
                return category

    return ""


def sample_frames_from_intervals(intervals: List[Tuple[int, int]],
                                  max_per_segment: int) -> List[int]:
    """
    从帧区间中采样帧号

    Args:
        intervals: [(start, end), ...]
        max_per_segment: 每个片段最多采样多少帧

    Returns:
        采样的帧号列表
    """
    frames = []

    for start, end in intervals:
        segment_length = end - start + 1

        if max_per_segment == "all" or segment_length <= max_per_segment:
            # 全部保留
            frames.extend(range(start, end + 1))
        else:
            # 均匀采样
            step = segment_length / max_per_segment
            for i in range(max_per_segment):
                frame_num = int(start + i * step)
                frames.append(frame_num)

    return sorted(set(frames))


def parse_single_file(filepath: str) -> Dict:
    """
    解析单个 VCD 文件

    Returns:
        {
            "filepath": str,
            "session": str,
            "actions": [...],
            "matched": {category: [frame_numbers]},
            "stats": {category: {"segments": N, "total_frames": N}}
        }
    """
    result = {
        "filepath": filepath,
        "session": os.path.basename(os.path.dirname(filepath)),
        "actions": [],
        "matched": defaultdict(list),
        "stats": defaultdict(lambda: {"segments": 0, "total_frames": 0})
    }

    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        print(f"  ⚠️ JSON 解析失败: {filepath} ({e})")
        return result

    if not is_vcd_file(data):
        return result

    vcd_root = get_vcd_root(data)
    actions = parse_actions(vcd_root)
    result["actions"] = actions

    # 匹配行为
    for action in actions:
        category = match_action(action, TARGET_ACTIONS)
        if not category:
            continue

        # 采样帧号
        sampled = sample_frames_from_intervals(
            action["frame_intervals"],
            SAMPLE_PER_SEGMENT
        )

        result["matched"][category].extend(sampled)

        # 统计
        result["stats"][category]["segments"] += len(action["frame_intervals"])
        total = sum(end - start + 1 for start, end in action["frame_intervals"])
        result["stats"][category]["total_frames"] += total

    # 去重
    for category in result["matched"]:
        result["matched"][category] = sorted(set(result["matched"][category]))

    return result


def main():
    """主函数"""
    print("=" * 60)
    print("  DMD VCD 标注解析脚本")
    print("=" * 60)
    print(f"  DMD 根目录:    {DMD_ROOT}")
    print(f"  目标帧输出:    {OUTPUT_TARGET_FRAMES}")
    print(f"  每段采样数:    {SAMPLE_PER_SEGMENT}")
    print(f"  目标行为类别:  {list(TARGET_ACTIONS.keys())}")
    print("=" * 60)

    # 检查目录
    if not os.path.exists(DMD_ROOT):
        print(f"\n❌ DMD 数据集目录不存在: {DMD_ROOT}")
        print("请先下载 DMD 数据集并修改 DMD_ROOT 变量")
        sys.exit(1)

    # 搜索 VCD 文件
    print("\n🔍 正在搜索 VCD 标注文件...")
    json_files = find_vcd_files(DMD_ROOT)
    print(f"   找到 {len(json_files)} 个 JSON 文件")

    if not json_files:
        print("❌ 没有找到 JSON 标注文件，请检查 DMD_ROOT 路径")
        sys.exit(1)

    # 解析所有文件
    print("\n📖 开始解析标注文件...")
    all_results = []
    global_stats = defaultdict(lambda: {"segments": 0, "total_frames": 0, "sampled_frames": 0})
    global_target_frames = defaultdict(list)  # {video_key: [frames]}

    vcd_count = 0

    for i, filepath in enumerate(json_files, 1):
        result = parse_single_file(filepath)

        if not result["actions"]:
            continue  # 不是 VCD 文件或没有 actions

        vcd_count += 1
        all_results.append(result)

        # 打印该文件的发现
        if result["matched"]:
            print(f"\n  [{i}/{len(json_files)}] {os.path.basename(filepath)}")
            print(f"    Session: {result['session']}")

            for category, frames in result["matched"].items():
                stats = result["stats"][category]
                print(f"    ✅ {category}: {stats['segments']} 个片段, "
                      f"{stats['total_frames']} 帧(总), {len(frames)} 帧(采样)")

                # 汇总全局统计
                global_stats[category]["segments"] += stats["segments"]
                global_stats[category]["total_frames"] += stats["total_frames"]
                global_stats[category]["sampled_frames"] += len(frames)

                # 生成 video_key → 用 session + face_rgb 作为键
                video_key = f"face_rgb"  # DMD 面部视频通常命名为 face_rgb
                full_key = f"{result['session']}_{video_key}"
                global_target_frames[full_key].extend(frames)

    # 去重和排序
    for key in global_target_frames:
        global_target_frames[key] = sorted(set(global_target_frames[key]))

    # ====== 输出统计报告 ======
    print("\n" + "=" * 60)
    print("  解析完成 — 统计汇总")
    print("=" * 60)
    print(f"  VCD 文件数:  {vcd_count}")
    print(f"  有效标注:    {len(all_results)} 个文件")
    print()

    if not global_stats:
        print("  ⚠️ 没有找到匹配的行为标注")
        print("  可能原因:")
        print("    1. 标注文件使用了不同的关键词格式")
        print("    2. 下载的不是 Drowsiness/Distraction 子集")
        print("\n  调试信息 — 所有发现的 action 名称:")

        all_action_names = set()
        for result in all_results:
            for action in result["actions"]:
                all_action_names.add(f"{action['name']} (type: {action['type']})")

        for name in sorted(all_action_names):
            print(f"    - {name}")

        print("\n  请根据上面的名称更新 TARGET_ACTIONS 配置")
    else:
        # 你的模型类别 ↔ DMD 发现的数据对照
        print(f"  {'类别':<12} {'片段数':>8} {'总帧数':>10} {'采样帧数':>10}")
        print(f"  {'-' * 12} {'-' * 8} {'-' * 10} {'-' * 10}")

        total_sampled = 0
        for category in TARGET_ACTIONS:
            if category in global_stats:
                s = global_stats[category]
                print(f"  {category:<12} {s['segments']:>8} {s['total_frames']:>10} {s['sampled_frames']:>10}")
                total_sampled += s["sampled_frames"]
            else:
                print(f"  {category:<12} {'0':>8} {'0':>10} {'0':>10}")

        print(f"  {'-' * 12} {'-' * 8} {'-' * 10} {'-' * 10}")
        print(f"  {'合计':<12} {'':>8} {'':>10} {total_sampled:>10}")

    # ====== 保存目标帧文件 ======
    if global_target_frames:
        # 转换为可序列化的格式
        output_data = {k: v for k, v in global_target_frames.items()}

        with open(OUTPUT_TARGET_FRAMES, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)

        print(f"\n  💾 目标帧文件已保存: {OUTPUT_TARGET_FRAMES}")
        print(f"     共 {sum(len(v) for v in output_data.values())} 帧")

        print(f"\n  💡 下一步:")
        print(f"     1. 修改 chouzhen.py 中的 TARGET_FRAMES_FILE 为:")
        print(f"        TARGET_FRAMES_FILE = r\"{OUTPUT_TARGET_FRAMES}\"")
        print(f"     2. 运行 chouzhen.py 只抽取这些有标注的帧")
    else:
        print(f"\n  ⚠️ 没有生成目标帧文件（未找到匹配的行为标注）")

    # ====== 保存详细报告 ======
    with open(OUTPUT_REPORT, 'w', encoding='utf-8') as f:
        f.write("DMD VCD 标注解析报告\n")
        f.write(f"生成时间: {__import__('datetime').datetime.now()}\n")
        f.write("=" * 60 + "\n\n")

        for result in all_results:
            f.write(f"文件: {result['filepath']}\n")
            f.write(f"Session: {result['session']}\n")
            f.write(f"Actions 总数: {len(result['actions'])}\n")

            for action in result["actions"]:
                category = match_action(action, TARGET_ACTIONS)
                marker = f" → [{category}]" if category else ""
                f.write(f"  - {action['name']} (type: {action['type']}){marker}\n")
                for start, end in action["frame_intervals"]:
                    f.write(f"    帧: {start} ~ {end} ({end - start + 1} 帧)\n")

            f.write("\n")

    print(f"  📄 详细报告已保存: {OUTPUT_REPORT}")
    print("=" * 60)


if __name__ == "__main__":
    main()
