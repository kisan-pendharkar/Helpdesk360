import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { ticketApi } from '../../api/ticketApi';

export const fetchTickets = createAsyncThunk(
  'tickets/fetchTickets',
  async (filters = {}) => {
    const data = await ticketApi.getTickets(filters);
    return data;
  }
);

export const fetchTicketById = createAsyncThunk(
  'tickets/fetchTicketById',
  async (ticketId) => {
    const data = await ticketApi.getTicketById(ticketId);
    return data;
  }
);

export const createTicket = createAsyncThunk(
  'tickets/createTicket',
  async (ticketData) => {
    const data = await ticketApi.createTicket(ticketData);
    return data;
  }
);

export const updateTicket = createAsyncThunk(
  'tickets/updateTicket',
  async ({ ticketId, data }) => {
    const result = await ticketApi.updateTicket(ticketId, data);
    return result;
  }
);

export const addComment = createAsyncThunk(
  'tickets/addComment',
  async ({ ticketId, comment }) => {
    const data = await ticketApi.addComment(ticketId, comment);
    return data;
  }
);

export const fetchComments = createAsyncThunk(
  'tickets/fetchComments',
  async (ticketId) => {
    const data = await ticketApi.getComments(ticketId);
    return { ticketId, comments: data };
  }
);

export const fetchCategories = createAsyncThunk(
  'tickets/fetchCategories',
  async () => {
    const data = await ticketApi.getCategories();
    return data;
  }
);

const ticketSlice = createSlice({
  name: 'tickets',
  initialState: {
    list: [],
    currentTicket: null,
    comments: {},
    categories: [],
    loading: false,
    error: null,
    filters: {
      status: null,
      priority: null,
      assigned_to_me: false,
      search: '',
    },
  },
  reducers: {
    setFilters: (state, action) => {
      state.filters = { ...state.filters, ...action.payload };
    },
    clearCurrentTicket: (state) => {
      state.currentTicket = null;
    },
    clearError: (state) => {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      // Fetch Tickets
      .addCase(fetchTickets.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchTickets.fulfilled, (state, action) => {
        state.loading = false;
        state.list = action.payload;
      })
      .addCase(fetchTickets.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message;
      })
      // Fetch Ticket By ID
      .addCase(fetchTicketById.pending, (state) => {
        state.loading = true;
      })
      .addCase(fetchTicketById.fulfilled, (state, action) => {
        state.loading = false;
        state.currentTicket = action.payload;
      })
      .addCase(fetchTicketById.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message;
      })
      // Create Ticket
      .addCase(createTicket.pending, (state) => {
        state.loading = true;
      })
      .addCase(createTicket.fulfilled, (state, action) => {
        state.loading = false;
        state.list.unshift(action.payload);
      })
      .addCase(createTicket.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message;
      })
      // Update Ticket
      .addCase(updateTicket.fulfilled, (state, action) => {
        const index = state.list.findIndex(
          (t) => t.ticket_id === action.payload.ticket_id
        );
        if (index !== -1) {
          state.list[index] = action.payload;
        }
        if (state.currentTicket?.ticket_id === action.payload.ticket_id) {
          state.currentTicket = action.payload;
        }
      })
      // Fetch Comments
      .addCase(fetchComments.fulfilled, (state, action) => {
        state.comments[action.payload.ticketId] = action.payload.comments;
      })
      // Add Comment
      .addCase(addComment.fulfilled, (state, action) => {
        const ticketId = action.payload.ticket_id;
        if (state.comments[ticketId]) {
          state.comments[ticketId].push(action.payload);
        }
      })
      // Fetch Categories
      .addCase(fetchCategories.fulfilled, (state, action) => {
        state.categories = action.payload;
      });
  },
});

export const { setFilters, clearCurrentTicket, clearError } = ticketSlice.actions;
export default ticketSlice.reducer;
