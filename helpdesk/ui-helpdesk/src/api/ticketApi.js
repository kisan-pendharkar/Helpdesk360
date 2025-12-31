import api from './axiosConfig';

export const ticketApi = {
  getTickets: async (filters) => {
    const response = await api.get('/api/tickets', { params: filters });
    return response.data;
  },

  getTicketById: async (ticketId) => {
    const response = await api.get(`/api/tickets/${ticketId}`);
    return response.data;
  },

  createTicket: async (ticketData) => {
    const response = await api.post('/api/tickets', ticketData);
    return response.data;
  },

  updateTicket: async (ticketId, data) => {
    const response = await api.patch(`/api/tickets/${ticketId}`, data);
    return response.data;
  },

  addComment: async (ticketId, comment) => {
    const response = await api.post(`/api/tickets/${ticketId}/comments`, comment);
    return response.data;
  },

  getComments: async (ticketId) => {
    const response = await api.get(`/api/tickets/${ticketId}/comments`);
    return response.data;
  },

  getCategories: async () => {
    const response = await api.get('/api/tickets/categories/list');
    return response.data;
  },

  uploadAttachment: async (ticketId, file) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('entity_type', 'ticket');
    formData.append('entity_id', ticketId);

    const response = await api.post('/api/files/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return response.data;
  },
};
