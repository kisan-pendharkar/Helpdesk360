import api from './axiosConfig';

export const catalogApi = {
  getItems: async (category) => {
    const response = await api.get('/api/catalog/items', {
      params: category ? { category } : {},
    });
    return response.data;
  },

  createRequest: async (requestData) => {
    const response = await api.post('/api/catalog/requests', requestData);
    return response.data;
  },

  getMyRequests: async () => {
    const response = await api.get('/api/catalog/requests/my');
    return response.data;
  },

  respondToApproval: async (approvalId, decision) => {
    const response = await api.post(
      `/api/catalog/approvals/${approvalId}/respond`,
      decision
    );
    return response.data;
  },
};
