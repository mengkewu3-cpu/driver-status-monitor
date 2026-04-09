import axios from 'axios';

// 定义统一的基础 URL
const API_BASE_URL = 'http://localhost:8000';

// 创建 axios 实例
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 300000,  // 改为 5 分钟以支持较长视频的抽帧处理
  headers: {
    'Content-Type': 'application/json',
  },
});

// 请求拦截器
api.interceptors.request.use(
  (config) => {
    // 可以在这里添加 Token
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// 响应拦截器
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    // 统一处理报错
    console.error('API Error:', error.response?.data || error.message);
    // 这里未来可以接 Toast 提示
    return Promise.reject(error);
  }
);

export default api;
export { API_BASE_URL };
