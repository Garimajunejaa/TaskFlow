export interface User {
  id: string;
  email: string;
  name: string;
  created_at: string;
  updated_at: string;
}

export interface Task {
  id: string;
  title: string;
  description: string | null;
  status: 'todo' | 'in_progress' | 'completed';
  priority: 'low' | 'medium' | 'high' | 'urgent';
  user_id: string;
  due_date: string | null;
  created_at: string;
  updated_at: string;
  completed_at: string | null;
  is_overdue: boolean;
  ai_suggested_priority: string | null;
  ai_category: string | null;
  ai_estimated_hours: number | null;
}

export interface TaskStats {
  total: number;
  by_status: Record<string, number>;
  by_priority: Record<string, number>;
  overdue: number;
  completed_this_week: number;
}

export interface AuthResponse {
  message: string;
  user: User;
  access_token: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  password: string;
  name: string;
}

export interface TaskCreateRequest {
  title: string;
  description?: string;
  priority?: string;
  due_date?: string;
}

export interface TaskUpdateRequest {
  title?: string;
  description?: string;
  status?: string;
  priority?: string;
  due_date?: string;
}

export interface ApiResponse<T> {
  data?: T;
  error?: string;
  message?: string;
}
