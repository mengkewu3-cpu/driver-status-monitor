import os
import glob

def fix_dataset(dataset_dir="autodl_upload/merged_dataset_v2"):
    splits = ["train", "valid", "test"]
    
    fixed_polygon_count = 0
    removed_small_count = 0
    
    for split in splits:
        lbl_dir = os.path.join(dataset_dir, "labels", split)
        if not os.path.exists(lbl_dir):
            continue
            
        for file_name in os.listdir(lbl_dir):
            if not file_name.endswith(".txt"):
                continue
                
            file_path = os.path.join(lbl_dir, file_name)
            with open(file_path, "r") as f:
                lines = f.readlines()
            
            new_lines = []
            modified = False
            
            for line in lines:
                parts = line.strip().split()
                if len(parts) == 0:
                    continue
                
                c = parts[0]
                
                if len(parts) > 5 and len(parts) % 2 != 0:
                    # Polygon format: class x1 y1 x2 y2 ...
                    coords = list(map(float, parts[1:]))
                    xs = coords[0::2]
                    ys = coords[1::2]
                    
                    min_x, max_x = min(xs), max(xs)
                    min_y, max_y = min(ys), max(ys)
                    
                    w = max_x - min_x
                    h = max_y - min_y
                    xc = min_x + w / 2
                    yc = min_y + h / 2
                    
                    if w >= 0.005 and h >= 0.005:
                        new_lines.append(f"{c} {xc:.6f} {yc:.6f} {w:.6f} {h:.6f}\n")
                        fixed_polygon_count += 1
                    else:
                        removed_small_count += 1
                    modified = True
                    
                elif len(parts) == 5:
                    # Standard bbox format
                    w, h = float(parts[3]), float(parts[4])
                    if w < 0.005 or h < 0.005:
                        removed_small_count += 1
                        modified = True  # We modify the file by dropping this line
                    else:
                        new_lines.append(line) # keep as is
                        
            if modified:
                with open(file_path, "w") as f:
                    f.writelines(new_lines)
                    
    print(f"Fix completed!")
    print(f"Successfully converted polygon format to BBox: {fixed_polygon_count}")
    print(f"Successfully removed micro-bboxes count: {removed_small_count}")

if __name__ == '__main__':
    fix_dataset()
