import api from './axiosConfig';

export const changeApi = {
  getChanges: async (filters) => {
    const response = await api.get('/api/changes', { params: filters });
    return response.data;
  },

  getChangeById: async (changeId) => {
    const response = await api.get(`/api/changes/${changeId}`);
    return response.data;
  },

  createChange: async (changeData) => {
    const response = await api.post('/api/changes', changeData);
    return response.data;
  },

  submitForReview: async (changeId) => {
    const response = await api.post(`/api/changes/${changeId}/submit`);
    return response.data;
  },

  submitCABReview: async (changeId, review) => {
    const response = await api.post(
      `/api/changes/${changeId}/cab-review`,
      review
    );
    return response.data;
  },
};
