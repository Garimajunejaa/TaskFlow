import React, { createContext, useContext, useReducer, ReactNode, useEffect } from 'react';
import { Task, TaskStats, TaskCreateRequest, TaskUpdateRequest } from '../types';
import taskService from '../services/taskService';
import { useAuth } from './AuthContext';

interface TaskState {
  tasks: Task[];
  stats: TaskStats | null;
  isLoading: boolean;
  error: string | null;
}

interface TaskContextType extends TaskState {
  fetchTasks: () => Promise<void>;
  createTask: (task: TaskCreateRequest) => Promise<void>;
  updateTask: (id: string, updates: TaskUpdateRequest) => Promise<void>;
  deleteTask: (id: string) => Promise<void>;
  fetchStats: () => Promise<void>;
  clearError: () => void;
}

const TaskContext = createContext<TaskContextType | undefined>(undefined);

type TaskAction =
  | { type: 'TASKS_START' }
  | { type: 'TASKS_SUCCESS'; payload: Task[] }
  | { type: 'TASKS_FAILURE'; payload: string }
  | { type: 'CREATE_TASK'; payload: Task }
  | { type: 'UPDATE_TASK'; payload: Task }
  | { type: 'DELETE_TASK'; payload: string }
  | { type: 'STATS_SUCCESS'; payload: TaskStats }
  | { type: 'CLEAR_ERROR' };

const taskReducer = (state: TaskState, action: TaskAction): TaskState => {
  switch (action.type) {
    case 'TASKS_START':
      return { ...state, isLoading: true, error: null };
    case 'TASKS_SUCCESS':
      return {
        ...state,
        tasks: action.payload,
        isLoading: false,
        error: null,
      };
    case 'TASKS_FAILURE':
      return {
        ...state,
        isLoading: false,
        error: action.payload,
      };
    case 'CREATE_TASK':
      return {
        ...state,
        tasks: [action.payload, ...state.tasks],
      };
    case 'UPDATE_TASK':
      return {
        ...state,
        tasks: state.tasks.map(task =>
          task.id === action.payload.id ? action.payload : task
        ),
      };
    case 'DELETE_TASK':
      return {
        ...state,
        tasks: state.tasks.filter(task => task.id !== action.payload),
      };
    case 'STATS_SUCCESS':
      return {
        ...state,
        stats: action.payload,
      };
    case 'CLEAR_ERROR':
      return { ...state, error: null };
    default:
      return state;
  }
};

const initialState: TaskState = {
  tasks: [],
  stats: null,
  isLoading: false,
  error: null,
};

export const TaskProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [state, dispatch] = useReducer(taskReducer, initialState);
  const { user, isLoading: authLoading } = useAuth();

  const fetchTasks = async () => {
    if (!user) return; // Don't fetch if not authenticated
    
    dispatch({ type: 'TASKS_START' });
    try {
      const response = await taskService.getTasks();
      dispatch({ type: 'TASKS_SUCCESS', payload: response.tasks });
    } catch (error: any) {
      console.error('Fetch tasks error:', error);
      // Handle 401 errors more gracefully
      if (error.response?.status === 401) {
        dispatch({ type: 'TASKS_FAILURE', payload: 'Authentication expired. Please log in again.' });
      } else {
        const errorMessage = error.response?.data?.error || error.message || 'Failed to fetch tasks';
        dispatch({ type: 'TASKS_FAILURE', payload: errorMessage });
      }
    }
  };

  const createTask = async (task: TaskCreateRequest) => {
    if (!user) throw new Error('Not authenticated');
    
    try {
      const response = await taskService.createTask(task);
      dispatch({ type: 'CREATE_TASK', payload: response.task });
      // Refresh stats after creating task
      fetchStats().catch(err => console.error('Refresh stats after create error:', err));
    } catch (error: any) {
      console.error('Create task error:', error);
      const errorMessage = error.response?.data?.error || 'Failed to create task';
      dispatch({ type: 'TASKS_FAILURE', payload: errorMessage });
      throw error;
    }
  };

  const updateTask = async (id: string, updates: TaskUpdateRequest) => {
    if (!user) throw new Error('Not authenticated');
    
    try {
      const response = await taskService.updateTask(id, updates);
      dispatch({ type: 'UPDATE_TASK', payload: response.task });
      // Refresh stats after updating task
      fetchStats().catch(err => console.error('Refresh stats after update error:', err));
    } catch (error: any) {
      console.error('Update task error:', error);
      const errorMessage = error.response?.data?.error || 'Failed to update task';
      dispatch({ type: 'TASKS_FAILURE', payload: errorMessage });
      throw error;
    }
  };

  const deleteTask = async (id: string) => {
    if (!user) throw new Error('Not authenticated');
    
    try {
      await taskService.deleteTask(id);
      dispatch({ type: 'DELETE_TASK', payload: id });
      // Refresh stats after deleting task
      fetchStats().catch(err => console.error('Refresh stats after delete error:', err));
    } catch (error: any) {
      console.error('Delete task error:', error);
      const errorMessage = error.response?.data?.error || 'Failed to delete task';
      dispatch({ type: 'TASKS_FAILURE', payload: errorMessage });
      throw error;
    }
  };

  const fetchStats = async () => {
    if (!user) return; // Don't fetch if not authenticated
    
    try {
      const response = await taskService.getStats();
      dispatch({ type: 'STATS_SUCCESS', payload: response.stats });
    } catch (error: any) {
      console.error('Fetch stats error:', error);
      // Handle 401 errors more gracefully
      if (error.response?.status === 401) {
        dispatch({ type: 'TASKS_FAILURE', payload: 'Authentication expired. Please log in again.' });
      } else {
        const errorMessage = error.response?.data?.error || error.message || 'Failed to fetch stats';
        dispatch({ type: 'TASKS_FAILURE', payload: errorMessage });
      }
    }
  };

  const clearError = () => {
    dispatch({ type: 'CLEAR_ERROR' });
  };

  // Auto-fetch data when user logs in
  useEffect(() => {
    if (user && !authLoading) {
      // Add a small delay to ensure token is properly set
      const timer = setTimeout(() => {
        // Add timeout to prevent infinite loading
        const timeoutId = setTimeout(() => {
          dispatch({ type: 'TASKS_FAILURE', payload: 'Request timeout - please try again' });
        }, 10000); // 10 second timeout

        Promise.all([
          fetchTasks().catch(err => console.error('Auto fetchTasks error:', err)),
          fetchStats().catch(err => console.error('Auto fetchStats error:', err))
        ]).finally(() => {
          clearTimeout(timeoutId);
        });
      }, 500); // 500ms delay

      return () => clearTimeout(timer);
    }
  }, [user, authLoading]);

  const value: TaskContextType = {
    ...state,
    fetchTasks,
    createTask,
    updateTask,
    deleteTask,
    fetchStats,
    clearError,
  };

  return (
    <TaskContext.Provider value={value}>
      {children}
    </TaskContext.Provider>
  );
};

export const useTask = () => {
  const context = useContext(TaskContext);
  if (context === undefined) {
    throw new Error('useTask must be used within a TaskProvider');
  }
  return context;
};
