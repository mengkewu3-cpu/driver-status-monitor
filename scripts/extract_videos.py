"""
Step 1: Extract s1 and s4 rgb_face.mp4 from tar.gz
Step 2: Extract drinking frames from the videos
"""
import tarfile, sys, os, json

tar_path = r"E:\GraduationProject\dmd_data\dmd\dmd-dataset-rgb_ir-gA-1.tar.gz"
extract_dir = r"E:\GraduationProject\dmd_data"

# Target video files
targets = [
    "dmd/gA/1/s1/gA_1_s1_2019-03-08T09;31;15+01;00_rgb_face.mp4",
    "dmd/gA/1/s4/gA_1_s4_2019-03-22T11;49;58+01;00_rgb_face.mp4",
]

print("=" * 60)
print("Step 1: Extracting rgb_face.mp4 videos from tar.gz")
print("=" * 60)
sys.stdout.flush()

t = tarfile.open(tar_path, "r:gz")
for m in t:
    if m.name in targets:
        print(f"  Extracting: {m.name} ({m.size/1024/1024:.0f} MB)...")
        sys.stdout.flush()
        t.extract(m, extract_dir, filter='data')
        print(f"  Done!")
        sys.stdout.flush()
t.close()

# Verify
for target in targets:
    full = os.path.join(extract_dir, target)
    if os.path.exists(full):
        print(f"  OK: {full} ({os.path.getsize(full)/1024/1024:.0f} MB)")
    else:
        print(f"  MISSING: {full}")

print("\nStep 1 complete!")
