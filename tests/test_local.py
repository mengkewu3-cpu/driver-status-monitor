from ultralytics import YOLO
import sys

try:
    print("Loading model...")
    model = YOLO('../ultralytics/runs/detect/runs/train/driving_final_exp3/weights/best.pt')
    print("Model loaded. Classes:", model.names)
    
    test_img = '../drinking_frames/drinking_s1_frame001376.jpg'
    print(f"Testing on {test_img}...")
    
    results = model(test_img, conf=0.1)
    
    detections = []
    for r in results:
        boxes = r.boxes
        for box in boxes:
            class_id = int(box.cls[0].item())
            confidence = float(box.conf[0].item())
            bbox = box.xyxy[0].tolist()
            class_name = model.names[class_id]
            detections.append((class_name, confidence))
            
    print("Detections:")
    print(detections)
except Exception as e:
    print(f"Error: {e}")
