import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const uploadResume = async (file, userId = 1) => {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('user_id', userId);
  
  const response = await api.post('/upload-resume', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return response.data;
};

export const uploadJobDescription = async (title, company, text, userId = 1) => {
  const response = await api.post('/upload-jd', {
    user_id: userId,
    title,
    company,
    raw_text: text,
  });
  return response.data;
};

export const analyzeMatch = async (resumeId, jdId, userId = 1) => {
  const response = await api.post('/analyze', {
    resume_id: resumeId,
    jd_id: jdId,
    user_id: userId,
  });
  return response.data;
};

export const generatePlan = async (matchId, hoursPerWeek = 15, userId = 1) => {
  const response = await api.post('/plan', {
    match_id: matchId,
    user_id: userId,
    time_available_per_week: hoursPerWeek,
  });
  return response.data;
};

export const getTasks = async (planId) => {
  const response = await api.get(`/tasks/${planId}`);
  return response.data;
};

export const updateTask = async (taskId, status, hoursSpent, notes, userId = 1) => {
  const response = await api.put('/update-task', {
    task_id: taskId,
    user_id: userId,
    status,
    hours_spent: hoursSpent,
    notes,
  });
  return response.data;
};

export default api;