import api from './axiosConfig';

export const knowledgeBaseApi = {
  searchArticles: async (query, filters) => {
    const response = await api.get('/api/articles/search', {
      params: { query, ...filters },
    });
    return response.data;
  },

  getArticles: async (filters) => {
    const response = await api.get('/api/articles', { params: filters });
    return response.data;
  },

  getArticleById: async (articleId) => {
    const response = await api.get(`/api/articles/${articleId}`);
    return response.data;
  },

  createArticle: async (articleData) => {
    const response = await api.post('/api/articles', articleData);
    return response.data;
  },

  updateArticle: async (articleId, data) => {
    const response = await api.patch(`/api/articles/${articleId}`, data);
    return response.data;
  },

  recordFeedback: async (articleId, helpful) => {
    const response = await api.post(`/api/articles/${articleId}/feedback`, {
      helpful,
    });
    return response.data;
  },

  getCategories: async () => {
    const response = await api.get('/api/articles/categories/list');
    return response.data;
  },
};
