import os
import shutil

zip_path = r'e:\GraduationProject\autodl_upload.zip'
final_zip_name = r'e:\GraduationProject\autodl_upload_final'
final_zip_path = r'e:\GraduationProject\autodl_upload_final.zip'

if os.path.exists(zip_path):
    print("Deleting corrupted zip file...")
    os.remove(zip_path)

if os.path.exists(final_zip_path):
    os.remove(final_zip_path)

print("Starting compression (39,000+ files, please wait...)")
shutil.make_archive(final_zip_name, 'zip', r'e:\GraduationProject\autodl_upload')
size = os.path.getsize(final_zip_path) / (1024*1024)
print(f"Compression Success! Final Size: {size:.2f} MB")
