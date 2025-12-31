import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { catalogApi } from '../../api/catalogApi';

export const fetchCatalogItems = createAsyncThunk(
  'catalog/fetchItems',
  async (category) => {
    const data = await catalogApi.getItems(category);
    return data;
  }
);

export const createServiceRequest = createAsyncThunk(
  'catalog/createRequest',
  async (requestData) => {
    const data = await catalogApi.createRequest(requestData);
    return data;
  }
);

export const fetchMyRequests = createAsyncThunk(
  'catalog/fetchMyRequests',
  async () => {
    const data = await catalogApi.getMyRequests();
    return data;
  }
);

const catalogSlice = createSlice({
  name: 'catalog',
  initialState: {
    items: [],
    myRequests: [],
    loading: false,
    error: null,
  },
  reducers: {
    clearError: (state) => {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchCatalogItems.pending, (state) => {
        state.loading = true;
      })
      .addCase(fetchCatalogItems.fulfilled, (state, action) => {
        state.loading = false;
        state.items = action.payload;
      })
      .addCase(fetchCatalogItems.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message;
      })
      .addCase(createServiceRequest.fulfilled, (state, action) => {
        state.myRequests.unshift(action.payload);
      })
      .addCase(fetchMyRequests.fulfilled, (state, action) => {
        state.myRequests = action.payload;
      });
  },
});

export const { clearError } = catalogSlice.actions;
export default catalogSlice.reducer;
