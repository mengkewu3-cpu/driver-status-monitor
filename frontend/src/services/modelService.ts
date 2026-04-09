import api from './api';

export const modelService = {
  // 获取当前模型配置
  getConfig: async () => {
    const response = await api.get('/api/model/config');
    return response.data;
  },

  // 更新模型配置
  updateConfig: async (conf: number, iou: number) => {
    const response = await api.post('/api/model/config', { conf, iou });
    return response.data;
  },

  // 重载模型
  reloadModel: async (path?: string, device?: string) => {
    const response = await api.post('/api/model/reload', { path, device });
    return response.data;
  },

  // 获取模型是否准备好
  getHealth: async () => {
    const response = await api.get('/api/model/health');
    return response.data;
  }
};
