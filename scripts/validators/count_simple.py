import os

def count_files(path, extensions):
    """统计指定目录下符合扩展名的文件数量"""
    if not os.path.exists(path):
        return 0
    return len([f for f in os.listdir(path) if f.endswith(extensions)])

datasets = {
    'distracted_drive': {
        'images': 'E:/GraduationProject/datasets/distracted_drive/train/images',
        'labels': 'E:/GraduationProject/datasets/distracted_drive/train/labels'
    },
    'driver_distraction': {
        'images': 'E:/GraduationProject/datasets/driver_distraction/train/images',
        'labels': 'E:/GraduationProject/datasets/driver_distraction/train/labels'
    },
    'roboflow_download': {
        'images': 'E:/GraduationProject/datasets/roboflow_download/train/images',
        'labels': 'E:/GraduationProject/datasets/roboflow_download/train/labels'
    },
    'merged_dataset': {
        'images_train': 'E:/GraduationProject/datasets/merged_dataset/images/train',
        'images_valid': 'E:/GraduationProject/datasets/merged_dataset/images/valid',
        'images_test': 'E:/GraduationProject/datasets/merged_dataset/images/test',
        'labels_train': 'E:/GraduationProject/datasets/merged_dataset/labels/train',
        'labels_valid': 'E:/GraduationProject/datasets/merged_dataset/labels/valid',
        'labels_test': 'E:/GraduationProject/datasets/merged_dataset/labels/test',
    },
    'balanced_dataset': {
        'images_train': 'E:/GraduationProject/datasets/balanced_dataset/images/train',
        'images_valid': 'E:/GraduationProject/datasets/balanced_dataset/images/valid',
        'images_test': 'E:/GraduationProject/datasets/balanced_dataset/images/test',
        'labels_train': 'E:/GraduationProject/datasets/balanced_dataset/labels/train',
        'labels_valid': 'E:/GraduationProject/datasets/balanced_dataset/labels/valid',
        'labels_test': 'E:/GraduationProject/datasets/balanced_dataset/labels/test',
    }
}

print("=== 数据集精确统计 ===\n")

for name, paths in datasets.items():
    print(f"--- {name} ---")

    if 'images_train' in paths:
        # merged/balanced 有多个 split
        total_img = 0
        total_lbl = 0
        for key, path in paths.items():
            if 'images' in key:
                cnt = count_files(path, ('.jpg', '.png', '.jpeg'))
                print(f"  {key}: {cnt}")
                total_img += cnt
            else:
                cnt = count_files(path, '.txt')
                print(f"  {key}: {cnt}")
                total_lbl += cnt
        print(f"  总计: images={total_img}, labels={total_lbl}")
    else:
        # 原始数据只有 train
        img_cnt = count_files(paths['images'], ('.jpg', '.png', '.jpeg'))
        lbl_cnt = count_files(paths['labels'], '.txt')
        print(f"  train/images: {img_cnt}")
        print(f"  train/labels: {lbl_cnt}")

    print()
