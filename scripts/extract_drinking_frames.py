"""
Step 2: Extract drinking frames from s1 and s4 rgb_face.mp4
Uses OpenCV to read specific frame numbers and save as images.
"""
import cv2
import os
import sys

output_dir = r"E:\GraduationProject\drinking_frames"
os.makedirs(output_dir, exist_ok=True)

# Drinking frame intervals from the annotation analysis
drinking_data = {
    "s1": {
        "video": r"E:\GraduationProject\dmd_data\dmd\gA\1\s1\gA_1_s1_2019-03-08T09;31;15+01;00_rgb_face.mp4",
        "intervals": [
            (1376, 1395),
            (1466, 1725),
            (3099, 3240),
            (4320, 4485),
            (6360, 6542),
        ]
    },
    "s4": {
        "video": r"E:\GraduationProject\dmd_data\dmd\gA\1\s4\gA_1_s4_2019-03-22T11;49;58+01;00_rgb_face.mp4",
        "intervals": [
            (4715, 4995),
            (8634, 8845),
            (11708, 11948),
            (15742, 15991),
        ]
    }
}

# Sample strategy: take every Nth frame to avoid too many similar images
SAMPLE_EVERY = 5  # Take 1 frame every 5 frames

total_saved = 0

for session, data in drinking_data.items():
    video_path = data["video"]
    intervals = data["intervals"]
    
    print(f"\n{'='*50}")
    print(f"Processing {session}: {os.path.basename(video_path)}")
    
    if not os.path.exists(video_path):
        print(f"  ERROR: Video not found: {video_path}")
        continue
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"  ERROR: Cannot open video")
        continue
    
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    print(f"  Total frames: {total_frames}, FPS: {fps:.2f}")
    sys.stdout.flush()
    
    # Collect target frame numbers (sampled)
    target_frames = []
    for start, end in intervals:
        for fn in range(start, end + 1, SAMPLE_EVERY):
            target_frames.append(fn)
    
    print(f"  Drinking intervals: {len(intervals)}, Target frames to extract: {len(target_frames)}")
    sys.stdout.flush()
    
    session_saved = 0
    for i, frame_num in enumerate(target_frames):
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
        ret, frame = cap.read()
        
        if ret:
            filename = f"drinking_{session}_frame{frame_num:06d}.jpg"
            filepath = os.path.join(output_dir, filename)
            cv2.imwrite(filepath, frame)
            session_saved += 1
            
            if session_saved % 20 == 0:
                print(f"  ...saved {session_saved}/{len(target_frames)} frames")
                sys.stdout.flush()
        else:
            print(f"  WARNING: Failed to read frame {frame_num}")
    
    cap.release()
    total_saved += session_saved
    print(f"  Saved {session_saved} drinking frames from {session}")

print(f"\n{'='*50}")
print(f"COMPLETE! Total {total_saved} drinking frames saved to:")
print(f"  {output_dir}")
print(f"{'='*50}")
