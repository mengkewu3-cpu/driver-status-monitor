from ultralytics import YOLO
m = YOLO('E:/GraduationProject/backend/best.pt')
print('Names:', m.names)
print('NC:', len(m.names))
