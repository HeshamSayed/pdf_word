import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { SubscriptionState } from '../../types';
import api from '../../services/api';

const initialState: SubscriptionState = {
  plans: null,
  loading: false,
  error: null,
};

export const fetchSubscriptionPlans = createAsyncThunk(
  'subscription/fetchPlans',
  async (_, { rejectWithValue }) => {
    try {
      const response = await api.getSubscriptionPlans();
      return response.data;
    } catch (error: any) {
      return rejectWithValue(error.response?.data || 'Failed to fetch plans');
    }
  }
);

export const startTrial = createAsyncThunk(
  'subscription/startTrial',
  async (_, { rejectWithValue }) => {
    try {
      const response = await api.startTrial();
      return response.data;
    } catch (error: any) {
      return rejectWithValue(error.response?.data || 'Failed to start trial');
    }
  }
);

const subscriptionSlice = createSlice({
  name: 'subscription',
  initialState,
  reducers: {},
  extraReducers: (builder) => {
    builder.addCase(fetchSubscriptionPlans.pending, (state) => {
      state.loading = true;
    });
    builder.addCase(fetchSubscriptionPlans.fulfilled, (state, action) => {
      state.loading = false;
      state.plans = action.payload;
    });
    builder.addCase(fetchSubscriptionPlans.rejected, (state, action) => {
      state.loading = false;
      state.error = action.payload as string;
    });
  },
});

export default subscriptionSlice.reducer;
