import axios from 'axios';

const getApiBase = () => {
  const hostname = window.location.hostname;
  return `http://${hostname}:8080`;
};

const API_URL = import.meta.env.VITE_API_URL || getApiBase();

export const apiClient = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
  withCredentials: true,
});

apiClient.interceptors.response.use(
  response => response,
  error => {
    const msg = error.response?.data?.detail || error.message;
    return Promise.reject(new Error(msg));
  }
);

export const detectPlate = async (image) => {
  const response = await apiClient.post('/api/detect', { image });
  return response.data;
};

export const registerOwner = async (data) => {
  const response = await apiClient.post('/api/owners/register', data);
  return response.data;
};

export const getHistory = async (params = {}) => {
  const response = await apiClient.get('/api/history', { params });
  return response.data;
};

export const getStats = async (params = {}) => {
  const response = await apiClient.get('/api/stats', { params });
  return response.data;
};

export const exportExcel = async (params = {}) => {
  const response = await apiClient.get('/api/export/excel', {
    params,
    responseType: 'blob',
  });
  return response.data;
};

export const exportPdf = async (params = {}) => {
  const response = await apiClient.get('/api/export/pdf', {
    params,
    responseType: 'blob',
  });
  return response.data;
};

export const getRegisteredPlates = async (params = {}) => {
  const response = await apiClient.get('/api/plates', { params });
  return response.data;
};

export const deletePlate = async (id) => {
  const response = await apiClient.delete(`/api/plates/${id}`);
  return response.data;
};

export const getOwners = async (params = {}) => {
  const response = await apiClient.get('/api/owners', { params });
  return response.data;
};

export const getOwner = async (id) => {
  const response = await apiClient.get(`/api/owners/${id}`);
  return response.data;
};

export const updateDetection = async (id, data) => {
  const response = await apiClient.put(`/api/history/${id}`, data);
  return response.data;
};
