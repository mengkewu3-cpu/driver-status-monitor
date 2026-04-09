import cv2
import os


def extract_frames(video_path, output_folder, interval=1):
    """
    将视频按指定秒数间隔提取为图片
    :param video_path: 视频文件路径 (比如 'driving.mp4')
    :param output_folder: 图片保存的文件夹路径
    :param interval: 提取间隔（单位：秒，默认每1秒提取1张）
    """
    # 如果保存图片的文件夹不存在，就自动创建一个
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    # 打开视频文件
    cap = cv2.VideoCapture(video_path)
    # 获取视频的帧率（比如一秒30帧）
    fps = round(cap.get(cv2.CAP_PROP_FPS))
    frame_count = 0
    saved_count = 0
    print("开始提取图片，请稍候...")
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break  # 视频读完了就退出

        # 核心逻辑：每隔设定的秒数（fps * interval）保存一帧画面
        if frame_count % (fps * interval) == 0:
            # 给图片命名，比如 frame_0000.jpg, frame_0001.jpg
            save_path = os.path.join(output_folder, f"frame_{saved_count:04d}.jpg")
            cv2.imwrite(save_path, frame)
            saved_count += 1

        frame_count += 1

    cap.release()
    print(f"提取完成！共生成了 {saved_count} 张图片。")
    print(f"图片已保存在当前目录的 [{output_folder}] 文件夹中。")


# ================= 🚀 明天的使用说明 =================
# 1. 明天你录好视频后，把视频放进 GraduationProject 文件夹。
# 2. 把下面这行的 "my_video.mp4" 改成你实际的视频名字。
video_file = "IMG_1490.MOV"
output_dir = "my_dataset_images"  # 截取的图片会自动保存在这个新文件夹里

# 3. 执行提取（比如每 2 秒提取一张，这样一段 100 秒的视频正好提取 50 张图）
# 你可以根据你录制视频的总长度，调整这个 interval 的数值。
extract_frames(video_file, output_dir, interval=2)