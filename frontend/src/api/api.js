import axios from "axios";

// In dev, CRA's "proxy" field in package.json forwards /api calls to
// http://localhost:8000, so we can just use relative paths here.
const api = axios.create({
  baseURL: "/api",
});

export const uploadResume = (file, jobDescription) => {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("job_description", jobDescription || "");
  return api.post("/resumes/upload/", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
};

export const rescoreResume = (resumeId, jobDescription) =>
  api.post(`/resumes/${resumeId}/rescore/`, { job_description: jobDescription });

export const getResume = (resumeId) => api.get(`/resumes/${resumeId}/`);

export const generateInterviewQuestions = (resumeId, numQuestions, provider) =>
  api.post(`/resumes/${resumeId}/interview-questions/`, {
    num_questions: numQuestions,
    provider,
  });

export const getInterviewQuestions = (resumeId) =>
  api.get(`/resumes/${resumeId}/interview-questions/`);

export const sendChatMessage = (resumeId, message, provider) =>
  api.post(`/resumes/${resumeId}/chat/`, { message, provider });

export const getChatHistory = (resumeId) => api.get(`/resumes/${resumeId}/chat/`);

export default api;
