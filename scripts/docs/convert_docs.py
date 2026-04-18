# -*- coding: utf-8 -*-
import os
import glob

docs_dir = r'E:\GraduationProject\docs'
md_files = glob.glob(os.path.join(docs_dir, '**/*.md'), recursive=True)

for file_path in md_files:
    try:
        # Read with GBK encoding (Chinese Windows default)
        with open(file_path, 'r', encoding='gbk', errors='replace') as f:
            content = f.read()
        # Write as UTF-8 with BOM (for better Windows compatibility)
        with open(file_path, 'w', encoding='utf-8-sig') as f:
            f.write(content)
        print(f'Converted: {file_path}')
    except Exception as e:
        print(f'Error with {file_path}: {e}')

print(f'\nTotal: {len(md_files)} files processed')