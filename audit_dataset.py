import os
import glob
from collections import defaultdict

def audit_dataset():
    dataset_dir = "autodl_upload/merged_dataset_v2"
    
    if not os.path.exists(dataset_dir):
        print(f"Dataset dir not found: {dataset_dir}")
        return

    splits = ["train", "valid", "test"]
    
    classes = ["awake", "distracted", "fatigue", "drinking", "phone", "smoking", "yawn"]
    
    total_images = 0
    total_labels = 0
    errors = {
        "missing_label": [],
        "missing_image": [],
        "invalid_format": [],
        "out_of_bounds_bbox": [],
        "extreme_small_bbox": [],
        "invalid_class_id": []
    }
    
    class_stats = defaultdict(lambda: {"count": 0, "areas": [], "w_h_ratio": []})
    
    for split in splits:
        img_dir = os.path.join(dataset_dir, "images", split)
        lbl_dir = os.path.join(dataset_dir, "labels", split)
        
        if not os.path.exists(img_dir) or not os.path.exists(lbl_dir):
            continue
            
        images = set([os.path.splitext(f)[0] for f in os.listdir(img_dir) if f.endswith(('.jpg', '.png', '.jpeg'))])
        labels = set([os.path.splitext(f)[0] for f in os.listdir(lbl_dir) if f.endswith('.txt')])
        
        # Check mismatches
        for missing_lbl in images - labels:
            errors["missing_label"].append(f"{split}/{missing_lbl}")
        for missing_img in labels - images:
            errors["missing_image"].append(f"{split}/{missing_img}")
            
        total_images += len(images)
        total_labels += len(labels)
        
        # Check label contents
        for lbl_name in labels:
            lbl_path = os.path.join(lbl_dir, lbl_name + ".txt")
            with open(lbl_path, "r") as f:
                lines = f.readlines()
                
            for idx, line in enumerate(lines):
                parts = line.strip().split()
                if len(parts) == 0:
                    continue
                if len(parts) != 5:
                    errors["invalid_format"].append(f"{split}/{lbl_name}.txt L{idx+1}")
                    continue
                
                try:
                    c = int(parts[0])
                    x_c, y_c, w, h = map(float, parts[1:])
                    
                    if c < 0 or c > 6:
                        errors["invalid_class_id"].append(f"{split}/{lbl_name}.txt L{idx+1} Class={c}")
                        continue
                        
                    if not (0.0 <= x_c <= 1.0 and 0.0 <= y_c <= 1.0 and 0.0 <= w <= 1.0 and 0.0 <= h <= 1.0):
                        errors["out_of_bounds_bbox"].append(f"{split}/{lbl_name}.txt L{idx+1}")
                        continue
                        
                    if w < 0.005 or h < 0.005:  # smaller than ~3x3 pixels at 640p
                        errors["extreme_small_bbox"].append(f"{split}/{lbl_name}.txt L{idx+1} w={w:.4f} h={h:.4f} cls={classes[c]}")
                        
                    area = w * h
                    class_stats[c]["count"] += 1
                    class_stats[c]["areas"].append(area)
                    if h > 0:
                        class_stats[c]["w_h_ratio"].append(w/h)
                        
                except ValueError:
                    errors["invalid_format"].append(f"{split}/{lbl_name}.txt L{idx+1} (not numbers)")
                    
    print("===== FULL DATASET AUDIT REPORT =====")
    print(f"Total Images Checked: {total_images}")
    print(f"Total Labels Checked: {total_labels}")
    print("\n--- Errors Detected ---")
    for err_type, err_list in errors.items():
        if err_list:
            print(f"[ERROR] {err_type}: {len(err_list)} occurrences")
            if len(err_list) <= 10:
                for e in err_list:
                    print(f"   - {e}")
            else:
                for e in err_list[:5]:
                    print(f"   - {e}")
                print("   - ...")
        else:
            print(f"[OK] {err_type}: 0")
            
    print("\n--- Bounding Box Anomalies ---")
    for c_id, stats in sorted(class_stats.items()):
        cls_name = classes[c_id]
        count = stats["count"]
        if count == 0: continue
        areas = stats["areas"]
        ratios = stats["w_h_ratio"]
        min_a, max_a, avg_a = min(areas), max(areas), sum(areas)/len(areas)
        min_r, max_r, avg_r = min(ratios), max(ratios), sum(ratios)/len(ratios)
        
        warn_msg = ""
        # Extremely huge boxes?
        if max_a > 0.95:
            warn_msg += f" [WARN: Contains full-screen bbox > 95% area]"
        # Extremely small avg area?
        if avg_a < 0.01:
            warn_msg += f" [WARN: Avg area < 1% of image]"
        
        print(f"Class: {cls_name:<11} | Count: {count}")
        print(f"  Area (norm)  -> Min: {min_a:.5f}, Max: {max_a:.5f}, Avg: {avg_a:.5f}")
        print(f"  W/H Ratio    -> Min: {min_r:.2f}, Max: {max_r:.2f}, Avg: {avg_r:.2f} {warn_msg}")

if __name__ == "__main__":
    audit_dataset()
