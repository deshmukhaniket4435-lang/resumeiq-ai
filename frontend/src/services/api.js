import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || '/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('resumeai_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const message =
      error?.response?.data?.error ||
      error?.response?.data?.message ||
      error?.message ||
      'An unexpected error occurred.';
    return Promise.reject(new Error(message));
  }
);

export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  logout: () => api.post('/auth/logout'),
  me: () => api.get('/auth/me'),
  updateProfile: (data) => api.put('/auth/profile', data),
};

export const resumeAPI = {
  upload: (file, onUploadProgress) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/resumes/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress,
    });
  },
  list: () => api.get('/resumes'),
  getById: (id) => api.get(`/resumes/${id}`),
  getAnalysisById: (analysisId) => api.get(`/resumes/analysis/${analysisId}`),
  reanalyze: (id) => api.post(`/resumes/${id}/reanalyze`),
  remove: (id) => api.delete(`/resumes/${id}`),
  dashboard: () => api.get('/resumes/dashboard'),
  history: () => api.get('/resumes/history'),
  compare: (firstId, secondId) =>
    api.get('/resumes/compare', { params: { first_id: firstId, second_id: secondId } }),
  exportPdf: (analysisId) =>
    api.get(`/resumes/analysis/${analysisId}/export-pdf`, { responseType: 'blob' }),
};

export const jobsAPI = {
  list: (params) => api.get('/jobs', { params }),
  categories: () => api.get('/jobs/categories'),
  skills: () => api.get('/jobs/skills'),
  recommendations: (params) => api.get('/jobs/recommendations', { params }),
  roleIdentification: (params) => api.get('/jobs/role-identification', { params }),
  skillGap: (data) => api.post('/jobs/skill-gap', data),
  customJdMatch: (data) => api.post('/jobs/custom-jd-match', data),
};

export const coursesAPI = {
  list: (params) => api.get('/courses', { params }),
  recommendations: (params) => api.get('/courses/recommendations', { params }),
  recommendCustom: (data) => api.post('/courses/recommendations', data),
};

export const placementAPI = {
  analytics: (params) => api.get('/placement/analytics', { params }),
  predictSalary: (data) => api.post('/placement/predict-salary', data),
};

export const tpoAPI = {
  folderInfo: () => api.get('/tpo/folder-info'),
  rank: (formData) =>
    api.post('/tpo/rank', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 120000,
    }),
};

export const adminAPI = {
  analytics: () => api.get('/admin/analytics'),
  users: () => api.get('/admin/users'),
  toggleUserStatus: (userId, is_active) =>
    api.patch(`/admin/users/${userId}/status`, { is_active }),
  jobs: () => api.get('/admin/jobs'),
  createJob: (data) => api.post('/admin/jobs', data),
  updateJob: (id, data) => api.put(`/admin/jobs/${id}`, data),
  deleteJob: (id) => api.delete(`/admin/jobs/${id}`),
  categories: () => api.get('/admin/categories'),
  renameCategory: (data) => api.post('/admin/categories/rename', data),
};

export default api;
