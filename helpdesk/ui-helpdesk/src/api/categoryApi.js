import api from './axiosConfig';

export const categoryApi = {
  getCategories: async (includeInactive = false, parentOnly = false) => {
    const response = await api.get('/api/categories', {
      params: { include_inactive: includeInactive, parent_only: parentOnly },
    });
    return response.data;
  },

  getCategoryTree: async () => {
    const response = await api.get('/api/categories/tree');
    return response.data;
  },

  getCategoryById: async (categoryId) => {
    const response = await api.get(`/api/categories/${categoryId}`);
    return response.data;
  },

  getSubcategories: async (categoryId) => {
    const response = await api.get(`/api/categories/${categoryId}/subcategories`);
    return response.data;
  },

  createCategory: async (categoryData) => {
    const response = await api.post('/api/categories', categoryData);
    return response.data;
  },

  updateCategory: async (categoryId, categoryData) => {
    const response = await api.patch(`/api/categories/${categoryId}`, categoryData);
    return response.data;
  },

  deleteCategory: async (categoryId, force = false) => {
    const response = await api.delete(`/api/categories/${categoryId}`, {
      params: { force },
    });
    return response.data;
  },

  activateCategory: async (categoryId) => {
    const response = await api.post(`/api/categories/${categoryId}/activate`);
    return response.data;
  },

  createBulkCategories: async (categoriesData) => {
    const response = await api.post('/api/categories/bulk', categoriesData);
    return response.data;
  },
};