import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { Tool, Conversion } from '../../types';
import api from '../../services/api';

interface ToolsState {
  tools: Tool[];
  currentConversion: Conversion | null;
  conversionHistory: Conversion[];
  loading: boolean;
  error: string | null;
}

const initialState: ToolsState = {
  tools: [],
  currentConversion: null,
  conversionHistory: [],
  loading: false,
  error: null,
};

// Async thunks
export const fetchTools = createAsyncThunk(
  'tools/fetchTools',
  async (_, { rejectWithValue }) => {
    try {
      const response = await api.getTools();
      return response.data;
    } catch (error: any) {
      return rejectWithValue(error.response?.data || 'Failed to fetch tools');
    }
  }
);

export const uploadAndConvert = createAsyncThunk(
  'tools/uploadAndConvert',
  async (data: { file: File; tool: string }, { rejectWithValue }) => {
    try {
      const formData = new FormData();
      formData.append('file', data.file);
      formData.append('tool', data.tool);

      const response = await api.uploadAndConvert(formData);
      return response.data;
    } catch (error: any) {
      return rejectWithValue(error.response?.data || 'Upload failed');
    }
  }
);

export const checkConversionStatus = createAsyncThunk(
  'tools/checkStatus',
  async (conversionId: string, { rejectWithValue }) => {
    try {
      const response = await api.getConversionStatus(conversionId);
      return response.data;
    } catch (error: any) {
      return rejectWithValue(error.response?.data || 'Failed to check status');
    }
  }
);

export const fetchConversionHistory = createAsyncThunk(
  'tools/fetchHistory',
  async (_, { rejectWithValue }) => {
    try {
      const response = await api.getConversionHistory();
      return response.data;
    } catch (error: any) {
      return rejectWithValue(error.response?.data || 'Failed to fetch history');
    }
  }
);

const toolsSlice = createSlice({
  name: 'tools',
  initialState,
  reducers: {
    clearCurrentConversion: (state) => {
      state.currentConversion = null;
    },
    clearError: (state) => {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    // Fetch tools
    builder.addCase(fetchTools.pending, (state) => {
      state.loading = true;
    });
    builder.addCase(fetchTools.fulfilled, (state, action) => {
      state.loading = false;
      state.tools = action.payload;
    });
    builder.addCase(fetchTools.rejected, (state, action) => {
      state.loading = false;
      state.error = action.payload as string;
    });

    // Upload and convert
    builder.addCase(uploadAndConvert.pending, (state) => {
      state.loading = true;
      state.error = null;
    });
    builder.addCase(uploadAndConvert.fulfilled, (state, action) => {
      state.loading = false;
    });
    builder.addCase(uploadAndConvert.rejected, (state, action) => {
      state.loading = false;
      state.error = action.payload as string;
    });

    // Check status
    builder.addCase(checkConversionStatus.fulfilled, (state, action) => {
      state.currentConversion = action.payload;
    });

    // Fetch history
    builder.addCase(fetchConversionHistory.fulfilled, (state, action) => {
      state.conversionHistory = action.payload;
    });
  },
});

export const { clearCurrentConversion, clearError } = toolsSlice.actions;
export default toolsSlice.reducer;
