import os

def check_iou(box1, box2):
    # box: class, x_center, y_center, w, h
    x1_min = box1[1] - box1[3] / 2
    x1_max = box1[1] + box1[3] / 2
    y1_min = box1[2] - box1[4] / 2
    y1_max = box1[2] + box1[4] / 2
    
    x2_min = box2[1] - box2[3] / 2
    x2_max = box2[1] + box2[3] / 2
    y2_min = box2[2] - box2[4] / 2
    y2_max = box2[2] + box2[4] / 2
    
    inter_x_min = max(x1_min, x2_min)
    inter_x_max = min(x1_max, x2_max)
    inter_y_min = max(y1_min, y2_min)
    inter_y_max = min(y1_max, y2_max)
    
    if inter_x_max < inter_x_min or inter_y_max < inter_y_min:
        return 0.0
        
    inter_area = (inter_x_max - inter_x_min) * (inter_y_max - inter_y_min)
    box1_area = box1[3] * box1[4]
    box2_area = box2[3] * box2[4]
    
    iou = inter_area / float(box1_area + box2_area - inter_area)
    return iou

base_dir = r"e:\GraduationProject\datasets\merged_dataset_v2\labels\train"
overlapping_files = []
total_boxes = 0

for lbl_file in os.listdir(base_dir):
    if not lbl_file.endswith(".txt"): continue
    
    with open(os.path.join(base_dir, lbl_file), "r", encoding="utf-8") as f:
        boxes = []
        for line in f:
            parts = line.strip().split()
            if len(parts) == 5:
                boxes.append([float(x) for x in parts])
                total_boxes += 1
                
    # check overlaps
    for i in range(len(boxes)):
        for j in range(i+1, len(boxes)):
            iou = check_iou(boxes[i], boxes[j])
            if iou > 0.8: # very high overlap
                overlapping_files.append((lbl_file, boxes[i][0], boxes[j][0], iou))

print(f"总抽查标签框: {total_boxes}")
print(f"发现极高重叠度(IoU > 0.8)的标签数量: {len(overlapping_files)}")
if overlapping_files:
    print("示例:")
    for ex in overlapping_files[:5]:
        print(ex)
