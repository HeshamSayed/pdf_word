// User types
export interface User {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  subscription_tier: 'FREE' | 'PRO' | 'TRIAL';
  is_pro: boolean;
  is_trial_active: boolean;
  daily_conversions: number;
  total_conversions: number;
  ads_blocked_count: number;
  created_at: string;
}

export interface AuthState {
  user: User | null;
  tokens: {
    access: string;
    refresh: string;
  } | null;
  isAuthenticated: boolean;
  loading: boolean;
  error: string | null;
}

// Tool types
export interface Tool {
  id: string;
  name: string;
  description: string;
  icon: string;
  category: 'convert' | 'organize' | 'optimize';
  popular: boolean;
  search_volume?: string;
}

export interface Conversion {
  id: string;
  tool: string;
  tool_display: string;
  status: 'PENDING' | 'PROCESSING' | 'COMPLETED' | 'FAILED';
  status_display: string;
  original_filename: string;
  input_file_size: number;
  output_file_size: number;
  size_reduction_percentage?: number;
  processing_time?: number;
  error_message?: string;
  created_at: string;
  updated_at: string;
  completed_at?: string;
}

// Subscription types
export interface SubscriptionPlan {
  name: string;
  price: number;
  daily_limit: number;
  max_file_size: number;
  batch_processing: boolean;
  priority_processing: boolean;
  ads_enabled: boolean;
  batch_limit?: number;
  api_calls?: number;
}

export interface SubscriptionState {
  plans: {
    FREE: SubscriptionPlan;
    PRO: SubscriptionPlan;
  } | null;
  loading: boolean;
  error: string | null;
}

// Analytics types
export interface UserAnalytics {
  conversions: {
    total: number;
    successful: number;
    daily_remaining: number | string;
  };
  storage: {
    total_processed_mb: number;
  };
  favorite_tools: Array<{
    tool: string;
    count: number;
  }>;
  subscription: {
    tier: string;
    is_pro: boolean;
    ads_blocked: number;
    estimated_savings: string;
  };
}
