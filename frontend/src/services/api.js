import axios from "axios";

const api = axios.create({
  baseURL: "http://localhost:8000/api",
});

export const sendMessage = (data) => {
  return api.post("/chat", data);
};

export const uploadDocument = (formData) => {
  return api.post("/documents/upload", formData);
};

export const getDocuments = () => {
  return api.get("/documents");
};

export default api;