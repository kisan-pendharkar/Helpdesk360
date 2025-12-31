import api from './axiosConfig';

export const authApi = {
  login: async (credentials) => {
    const response = await api.post('/api/auth/login', credentials);
    return response.data;
  },

  register: async (userData) => {
    const response = await api.post('/api/auth/register', userData); 
    return response.data; 
  },

  getCurrentUser: async () => {
    const response = await api.get('/api/auth/me');
    return response.data;
  },

  updateProfile: async (data) => {
    const response = await api.patch('/api/auth/me', data);
    return response.data;
  },

  getUsers: async (params) => {
    const response = await api.get('/api/auth/users', { params });
    return response.data;
  },
};
