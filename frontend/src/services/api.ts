import axios, { AxiosInstance, AxiosError } from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

class ApiService {
  private api: AxiosInstance;

  constructor() {
    this.api = axios.create({
      baseURL: API_URL,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Request interceptor
    this.api.interceptors.request.use(
      (config) => {
        const tokens = localStorage.getItem('tokens');
        if (tokens) {
          const { access } = JSON.parse(tokens);
          config.headers.Authorization = `Bearer ${access}`;
        }
        return config;
      },
      (error) => Promise.reject(error)
    );

    // Response interceptor
    this.api.interceptors.response.use(
      (response) => response,
      async (error: AxiosError) => {
        const originalRequest: any = error.config;

        // If access token expired, try to refresh
        if (error.response?.status === 401 && !originalRequest._retry) {
          originalRequest._retry = true;

          try {
            const tokens = localStorage.getItem('tokens');
            if (tokens) {
              const { refresh } = JSON.parse(tokens);
              const response = await axios.post(`${API_URL}/auth/token/refresh/`, {
                refresh,
              });

              const newTokens = {
                access: response.data.access,
                refresh: refresh,
              };

              localStorage.setItem('tokens', JSON.stringify(newTokens));
              originalRequest.headers.Authorization = `Bearer ${response.data.access}`;

              return this.api(originalRequest);
            }
          } catch (refreshError) {
            localStorage.removeItem('tokens');
            localStorage.removeItem('user');
            window.location.href = '/login';
            return Promise.reject(refreshError);
          }
        }

        return Promise.reject(error);
      }
    );
  }

  // Authentication
  async register(data: { username: string; email: string; password: string; password2: string }) {
    return this.api.post('/auth/register/', data);
  }

  async login(data: { email: string; password: string }) {
    return this.api.post('/auth/login/', data);
  }

  async logout(refreshToken: string) {
    return this.api.post('/auth/logout/', { refresh_token: refreshToken });
  }

  async getProfile() {
    return this.api.get('/auth/profile/');
  }

  // Tools
  async getTools() {
    return this.api.get('/tools/list/');
  }

  async uploadAndConvert(formData: FormData) {
    return this.api.post('/tools/convert/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  }

  async batchUpload(formData: FormData) {
    return this.api.post('/tools/batch-convert/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  }

  async getConversionStatus(conversionId: string) {
    return this.api.get(`/tools/status/${conversionId}/`);
  }

  async downloadFile(conversionId: string) {
    return this.api.get(`/tools/download/${conversionId}/`, {
      responseType: 'blob',
    });
  }

  async getConversionHistory() {
    return this.api.get('/tools/history/');
  }

  // Subscriptions
  async getSubscriptionPlans() {
    return this.api.get('/subscriptions/plans/');
  }

  async startTrial() {
    return this.api.post('/subscriptions/trial/');
  }

  async createCheckoutSession(data: { success_url: string; cancel_url: string }) {
    return this.api.post('/subscriptions/checkout/', data);
  }

  async cancelSubscription() {
    return this.api.post('/subscriptions/cancel/');
  }

  // Analytics
  async getUserAnalytics() {
    return this.api.get('/analytics/user/');
  }
}

export default new ApiService();
