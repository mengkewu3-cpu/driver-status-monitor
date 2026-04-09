import tarfile, sys, os

tar_path = r"E:\GraduationProject\dmd_data\dmd\dmd-dataset-rgb_ir-gA-1.tar.gz"
extract_dir = r"E:\GraduationProject\dmd_data"

print(f"Extracting JSON files from: {tar_path}")
print(f"Target: {extract_dir}")
sys.stdout.flush()

t = tarfile.open(tar_path, "r:gz")
json_members = [m for m in t.getmembers() if m.name.endswith(".json")]
print(f"Found {len(json_members)} JSON files:")
for m in json_members:
    print(f"  {m.name} ({m.size:,} bytes)")
sys.stdout.flush()

for m in json_members:
    t.extract(m, extract_dir)
    print(f"  Extracted: {m.name}")
    sys.stdout.flush()

t.close()
print(f"\nDone! {len(json_members)} files extracted to {extract_dir}")
