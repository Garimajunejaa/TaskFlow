import axios from 'axios';
import { TaskCreateRequest, TaskUpdateRequest, Task, TaskStats } from '../types';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const taskService = {
  async getTasks(params?: {
    status?: string;
    priority?: string;
    page?: number;
    per_page?: number;
  }) {
    const response = await api.get('/tasks', { params });
    return response.data;
  },

  async getTask(id: string) {
    const response = await api.get(`/tasks/${id}`);
    return response.data;
  },

  async createTask(task: TaskCreateRequest) {
    const response = await api.post('/tasks', task);
    return response.data;
  },

  async updateTask(id: string, updates: TaskUpdateRequest) {
    const response = await api.put(`/tasks/${id}`, updates);
    return response.data;
  },

  async deleteTask(id: string) {
    const response = await api.delete(`/tasks/${id}`);
    return response.data;
  },

  async getStats() {
    const response = await api.get('/tasks/stats');
    return response.data;
  },
};

export default taskService;
