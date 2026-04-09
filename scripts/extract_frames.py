"""
DMD 数据集抽帧脚本
============================
功能：
  1. 扫描 DMD 目录中的视频文件（支持真实车辆 + 模拟器录制）
  2. 只提取 face 摄像头的 RGB 视频（你的模型只需要面部 RGB）
  3. 按指定帧间隔抽取关键帧
  4. 可配合 VCDjiexi.py 只抽取特定行为（如打哈欠）的帧

使用方法：
  1. 先修改下面的 DMD_ROOT 为你实际的 DMD 数据集解压路径
  2. 运行: python chouzhen.py
  3. 抽取的图片保存在 OUTPUT_DIR

DMD 目录结构（参考）：
  dmd_data/
  ├── gA/                        # 驾驶员组 A
  │   ├── gA_1/                  # 驾驶员 1
  │   │   ├── gA_1_s1/           # Session 1
  │   │   │   ├── face_rgb.avi   # 面部 RGB 视频
  │   │   │   ├── face_ir.avi    # 面部红外视频（不需要）
  │   │   │   ├── body_rgb.avi   # 身体 RGB 视频（不需要）
  │   │   │   ├── hands_rgb.avi  # 手部 RGB 视频（不需要）
  │   │   │   └── *.json         # VCD 标注文件
"""

import cv2
import os
import sys
import glob
import json
from datetime import datetime


# ========================== 配置区域 ==========================

# DMD 数据集根目录（下载解压后修改为你的实际路径）
DMD_ROOT = r"E:\GraduationProject\dmd_data\dmd"

# 输出目录
OUTPUT_DIR = r"E:\GraduationProject\dmd_frames"

# 抽帧间隔（每隔多少帧抽一张）
# DMD 视频通常是 30fps，设为 30 表示约每秒抽 1 张
FRAME_INTERVAL = 30

# 最大抽取帧数（防止抽太多）
MAX_FRAMES = 2000

# 只抽取特定帧号（由 VCDjiexi.py 生成，留空则全量抽帧）
# 如果指定了文件，只抽取文件中列出的帧号
TARGET_FRAMES_FILE = r"E:\GraduationProject\target_frames.json"

# 视频文件名关键词（只抽取面部 RGB）
VIDEO_KEYWORDS = ["rgb_face"]  # 只处理包含 "rgb_face" 的视频文件
VIDEO_EXCLUDE = ["ir", "depth", "mosaic"]  # 排除红外、深度、拼接视频

# 输出图片质量 (0-100, JPEG)
JPEG_QUALITY = 95

# ========================== 配置结束 ==========================


def find_videos(root_dir: str) -> list:
    """
    递归扫描 DMD 目录，找到所有符合条件的视频文件

    Returns:
        list of (video_path, session_name)
    """
    video_extensions = ('.avi', '.mp4', '.mkv', '.mov')
    videos = []

    for dirpath, dirnames, filenames in os.walk(root_dir):
        for filename in filenames:
            # 检查扩展名
            if not filename.lower().endswith(video_extensions):
                continue

            # 检查关键词（必须包含）
            name_lower = filename.lower()
            if VIDEO_KEYWORDS and not any(kw in name_lower for kw in VIDEO_KEYWORDS):
                continue

            # 检查排除关键词
            if any(ex in name_lower for ex in VIDEO_EXCLUDE):
                continue

            video_path = os.path.join(dirpath, filename)
            # 用父目录名作为 session 标识
            session_name = os.path.basename(dirpath)
            videos.append((video_path, session_name))

    return videos


def load_target_frames(filepath: str) -> dict:
    """
    加载由 VCDjiexi.py 生成的目标帧号文件

    Returns:
        dict: {video_key: set(frame_numbers)} 或 None
    """
    if not filepath or not os.path.exists(filepath):
        return None

    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # 转换为 set 以加速查找
    result = {}
    for key, frames in data.items():
        result[key] = set(frames)

    print(f"📋 已加载目标帧文件: {filepath}")
    for key, frames in result.items():
        print(f"   {key}: {len(frames)} 帧")

    return result


def extract_frames(video_path: str, session_name: str,
                   output_dir: str, target_frames: dict = None,
                   current_total: int = 0) -> int:
    """
    从单个视频中抽取帧

    Args:
        video_path: 视频文件路径
        session_name: Session 名称（用于命名）
        output_dir: 输出目录
        target_frames: 目标帧号 dict（None 则按间隔抽帧）
        current_total: 当前已抽取总数

    Returns:
        int: 本次抽取的帧数
    """
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        print(f"  ❌ 无法打开视频: {video_path}")
        return 0

    # 获取视频信息
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    print(f"  📹 视频信息: {total_frames} 帧, {fps:.1f} fps, {width}x{height}")

    # 确定要抽取的帧号
    video_key = os.path.basename(video_path).split('.')[0]

    if target_frames and video_key in target_frames:
        # 使用 VCDjiexi.py 生成的特定帧号
        frames_to_extract = sorted(target_frames[video_key])
        print(f"  🎯 目标模式: 将抽取 {len(frames_to_extract)} 帧")
    else:
        # 按间隔抽帧
        frames_to_extract = list(range(0, total_frames, FRAME_INTERVAL))
        print(f"  📊 间隔模式: 每 {FRAME_INTERVAL} 帧抽 1 帧, 预计 {len(frames_to_extract)} 帧")

    extracted = 0
    video_basename = os.path.splitext(os.path.basename(video_path))[0]

    for target_frame in frames_to_extract:
        # 检查是否超过最大限制
        if current_total + extracted >= MAX_FRAMES:
            print(f"  ⚠️ 已达到最大帧数限制 ({MAX_FRAMES}), 停止抽取")
            break

        # 跳转到目标帧
        cap.set(cv2.CAP_PROP_POS_FRAMES, target_frame)
        ret, frame = cap.read()

        if not ret:
            continue

        # 生成文件名: dmd_{session}_{video}_{frame:06d}.jpg
        filename = f"dmd_{session_name}_{video_basename}_{target_frame:06d}.jpg"
        output_path = os.path.join(output_dir, filename)

        # 保存图片
        cv2.imwrite(output_path, frame,
                    [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY])
        extracted += 1

    cap.release()
    return extracted


def main():
    """主函数"""
    print("=" * 60)
    print("  DMD 数据集抽帧脚本")
    print("=" * 60)
    print(f"  DMD 根目录:  {DMD_ROOT}")
    print(f"  输出目录:    {OUTPUT_DIR}")
    print(f"  抽帧间隔:    {FRAME_INTERVAL}")
    print(f"  最大帧数:    {MAX_FRAMES}")
    print(f"  目标帧文件:  {TARGET_FRAMES_FILE or '(未指定, 全量抽帧)'}")
    print("=" * 60)

    # 检查 DMD 目录
    if not os.path.exists(DMD_ROOT):
        print(f"\n❌ DMD 数据集目录不存在: {DMD_ROOT}")
        print("请先下载 DMD 数据集并修改 DMD_ROOT 变量")
        print("下载地址: https://dmd.vicomtech.org/#Download")
        sys.exit(1)

    # 创建输出目录
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # 查找视频文件
    print("\n🔍 正在扫描视频文件...")
    videos = find_videos(DMD_ROOT)

    if not videos:
        print("❌ 没有找到符合条件的视频文件")
        print(f"   搜索目录: {DMD_ROOT}")
        print(f"   关键词: {VIDEO_KEYWORDS}")
        print(f"   排除词: {VIDEO_EXCLUDE}")
        print("\n请检查:")
        print("  1. DMD_ROOT 路径是否正确？")
        print("  2. 数据集是否已解压？")
        print("  3. 视频文件名是否包含 'face'？")
        sys.exit(1)

    print(f"✅ 找到 {len(videos)} 个视频文件:")
    for vp, sn in videos:
        file_size = os.path.getsize(vp) / (1024 * 1024)  # MB
        print(f"   [{sn}] {os.path.basename(vp)} ({file_size:.1f} MB)")

    # 加载目标帧文件（可选）
    target_frames = load_target_frames(TARGET_FRAMES_FILE)

    # 开始抽帧
    print(f"\n🚀 开始抽帧...")
    start_time = datetime.now()
    total_extracted = 0

    for i, (video_path, session_name) in enumerate(videos, 1):
        print(f"\n[{i}/{len(videos)}] 处理: {os.path.basename(video_path)}")

        extracted = extract_frames(
            video_path=video_path,
            session_name=session_name,
            output_dir=OUTPUT_DIR,
            target_frames=target_frames,
            current_total=total_extracted
        )

        total_extracted += extracted
        print(f"  ✅ 本视频抽取: {extracted} 帧, 累计: {total_extracted} 帧")

        if total_extracted >= MAX_FRAMES:
            print(f"\n⚠️ 已达到最大帧数限制 ({MAX_FRAMES}), 结束处理")
            break

    # 统计信息
    elapsed = (datetime.now() - start_time).total_seconds()
    print("\n" + "=" * 60)
    print("  抽帧完成！")
    print("=" * 60)
    print(f"  总抽取帧数: {total_extracted}")
    print(f"  输出目录:   {OUTPUT_DIR}")
    print(f"  耗时:       {elapsed:.1f} 秒")

    # 统计输出目录大小
    total_size = sum(
        os.path.getsize(os.path.join(OUTPUT_DIR, f))
        for f in os.listdir(OUTPUT_DIR)
        if f.endswith('.jpg')
    ) / (1024 * 1024)
    print(f"  总大小:     {total_size:.1f} MB")
    print("=" * 60)

    print(f"\n💡 下一步:")
    print(f"  1. 运行 VCDjiexi.py 解析 VCD 标注（如果还没运行）")
    print(f"  2. 上传 {OUTPUT_DIR} 到 Roboflow 进行 bbox 标注")
    print(f"  3. 导出为 YOLOv8 格式后合并到训练集")


if __name__ == "__main__":
    main()
