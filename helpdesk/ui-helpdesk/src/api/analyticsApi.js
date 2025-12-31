import api from './axiosConfig';

export const analyticsApi = {
  getDashboardMetrics: async (startDate, endDate) => {
    const response = await api.get('/api/analytics/dashboard', {
      params: { start_date: startDate, end_date: endDate },
    });
    return response.data;
  },

  getSummaryReport: async (startDate, endDate) => {
    const response = await api.get('/api/analytics/reports/summary', {
      params: { start_date: startDate, end_date: endDate },
    });
    return response.data;
  },
};
