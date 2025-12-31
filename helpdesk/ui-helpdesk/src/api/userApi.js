import api from './axiosConfig';

export const userApi = {
  // Get all users with filters
  getUsers: async (filters = {}) => {
    const response = await api.get('/api/users', { params: filters });
    return response.data;
  },

  // Get user statistics
  getUserStats: async () => {
    const response = await api.get('/api/users/stats');
    return response.data;
  },

  // Get single user
  getUserById: async (userId) => {
    const response = await api.get(`/api/users/${userId}`);
    return response.data;
  },

  // Create user
  createUser: async (userData) => {
    const response = await api.post('/api/users', userData);
    return response.data;
  },

  // Create bulk users
  createBulkUsers: async (usersData) => {
    const response = await api.post('/api/users/bulk', usersData);
    return response.data;
  },

  // Update user
  updateUser: async (userId, userData) => {
    const response = await api.patch(`/api/users/${userId}`, userData);
    return response.data;
  },

  // Delete user
  deleteUser: async (userId, force = false) => {
    const response = await api.delete(`/api/users/${userId}`, {
      params: { force },
    });
    return response.data;
  },

  // Activate user
  activateUser: async (userId) => {
    const response = await api.post(`/api/users/${userId}/activate`);
    return response.data;
  },

  // Suspend user
  suspendUser: async (userId) => {
    const response = await api.post(`/api/users/${userId}/suspend`);
    return response.data;
  },

  // Reset password
  resetPassword: async (userId, newPassword) => {
    const response = await api.post(`/api/users/${userId}/reset-password`, {
      new_password: newPassword,
    });
    return response.data;
  },

  // Get departments
  getDepartments: async () => {
    const response = await api.get('/api/users/departments/list');
    return response.data;
  },

  // Create department
  createDepartment: async (departmentData) => {
    const response = await api.post('/api/users/departments', departmentData);
    return response.data;
  },
};