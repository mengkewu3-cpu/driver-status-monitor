import cv2
import numpy as np
import urllib.request
import json
import sys

writer = cv2.VideoWriter('test.mp4', cv2.VideoWriter_fourcc(*'mp4v'), 1, (100, 100))
writer.write(np.zeros((100, 100, 3), dtype=np.uint8))
writer.release()

import requests

try:
    files = {'file': ('test.mp4', open('test.mp4', 'rb'), 'video/mp4')}
    r = requests.post('http://127.0.0.1:8000/api/detect/video', files=files)
    print("Status:", r.status_code)
    print("Response:", r.text)
except Exception as e:
    # Fallback if requests fails
    print("Requests failed:", e)
    
    import mimetypes
    import urllib.request
    
    boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW"
    data = []
    data.append(f"--{boundary}")
    data.append('Content-Disposition: form-data; name="file"; filename="test.mp4"')
    data.append('Content-Type: video/mp4')
    data.append('')
    
    body = '\r\n'.join(data).encode('utf-8') + b'\r\n' + open('test.mp4', 'rb').read() + f'\r\n--{boundary}--\r\n'.encode('utf-8')
    
    req = urllib.request.Request("http://127.0.0.1:8000/api/detect/video", data=body)
    req.add_header('Content-Type', f'multipart/form-data; boundary={boundary}')
    try:
        resp = urllib.request.urlopen(req)
        print("Fallback Status:", resp.status)
        print("Fallback Response:", resp.read().decode())
    except urllib.error.HTTPError as he:
        print("Fallback Error:", he.code, he.read().decode())
