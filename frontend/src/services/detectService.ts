import api from './api';

export const detectService = {
  // 单图片上传检测
  uploadImage: async (file: File, conf?: number, iou?: number) => {
    const formData = new FormData();
    formData.append('file', file);
    if (conf !== undefined) formData.append('conf', conf.toString());
    if (iou !== undefined) formData.append('iou', iou.toString());

    const response = await api.post('/api/detect', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  // 批量图片检测
  uploadBatch: async (files: File[], conf?: number, iou?: number) => {
    const formData = new FormData();
    files.forEach(file => formData.append('files', file));
    if (conf !== undefined) formData.append('conf', conf.toString());
    if (iou !== undefined) formData.append('iou', iou.toString());

    const response = await api.post('/api/detect/batch', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  // 获取可检测的类别
  getClasses: async () => {
    const response = await api.get('/api/detect/classes');
    return response.data;
  },

  // 视频离线上传检测
  uploadVideo: async (file: File, conf?: number, iou?: number) => {
    const formData = new FormData();
    formData.append('file', file);
    if (conf !== undefined) formData.append('conf', conf.toString());
    if (iou !== undefined) formData.append('iou', iou.toString());

    const response = await api.post('/api/detect/video', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  }
};
