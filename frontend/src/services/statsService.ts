import api from './api';

export const statsService = {
  // 获取统计数据 (Today, Week, Month, Total)
  getStats: async () => {
    const response = await api.get('/api/stats');
    return response.data;
  },

  // 获取违规记录流水 (支持分页/查询)
  getViolations: async (limit: number = 50, action?: string, source?: string) => {
    const params = new URLSearchParams();
    params.append('limit', limit.toString());
    if (action) params.append('action', action);
    if (source) params.append('source', source);

    const response = await api.get(`/api/violations?${params.toString()}`);
    return response.data;
  },

  // 获取总体摘要信息
  getSummary: async () => {
    const response = await api.get('/api/summary');
    return response.data;
  },

  // 获取每日违规趋势
  getDailyTrend: async (days: number = 7) => {
    const response = await api.get(`/api/stats/daily?days=${days}`);
    return response.data;
  }
};
