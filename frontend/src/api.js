import axios from "axios";

const API_BASE_URL = "http://localhost:8001";

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

export const chatAPI = {
  sendMessage: async (message) => {
    const response = await api.post("/chat", { message });
    return response.data;
  },

  getHistory: async () => {
    const response = await api.get("/history");
    return response.data;
  },

  clearHistory: async () => {
    const response = await api.post("/clear-history");
    return response.data;
  },

  refreshDocuments: async () => {
    const response = await api.post("/refresh-documents");
    return response.data;
  },

  getHealth: async () => {
    const response = await api.get("/health");
    return response.data;
  },

  getStatus: async () => {
    const response = await api.get("/status");
    return response.data;
  },

  searchDocuments: async (query) => {
    const response = await api.post("/search", { message: query });
    return response.data;
  },
};

export default api;
