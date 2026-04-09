import tarfile, sys, os

tar_path = r"E:\GraduationProject\dmd_data\dmd\dmd-dataset-rgb_ir-gA-1.tar.gz"
output_path = r"E:\GraduationProject\dmd_rgbir_full_contents.txt"

print(f"File: {tar_path}")
print(f"Size: {os.path.getsize(tar_path):,} bytes ({os.path.getsize(tar_path)/1024/1024/1024:.2f} GB)")
print("Scanning contents...")
sys.stdout.flush()

with open(output_path, "w", encoding="utf-8") as out:
    try:
        t = tarfile.open(tar_path, "r:gz")
        count = 0
        json_files = []
        for m in t:
            dtype = "DIR" if m.isdir() else "FILE"
            sz = f"{m.size:,}" if not m.isdir() else "-"
            line = f"[{dtype}] {m.name}  ({sz})"
            out.write(line + "\n")
            count += 1
            if m.name.endswith(".json"):
                json_files.append(m.name)
            # Print progress every 50 entries
            if count % 50 == 0:
                print(f"  ...scanned {count} entries")
                sys.stdout.flush()
        t.close()
        out.write(f"\n--- Total: {count} entries ---\n")
        out.write(f"\n--- JSON annotation files ---\n")
        for jf in json_files:
            out.write(f"  {jf}\n")
        print(f"\nDone! {count} entries, {len(json_files)} JSON files")
        print(f"JSON files found:")
        for jf in json_files:
            print(f"  {jf}")
    except Exception as e:
        out.write(f"\nError: {e}\n")
        print(f"Error: {e}")

print(f"\nFull list saved to: {output_path}")
