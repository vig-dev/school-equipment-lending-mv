import axios from "axios";

const api = axios.create({
  baseURL: "/api",
});

// -------- Dashboard --------
export const getAllEquipment = () => api.get("/dashboard/equipment");
export const searchEquipment = (params) =>
  api.get("/dashboard/equipment/search", { params });

// -------- Equipment --------
export const addEquipment = (data, token) =>
  api.post("/equipment/", data, {
    headers: { Authorization: `Bearer ${token}` },
  });

export const updateEquipment = (id, data, token) =>
  api.put(`/equipment/${id}`, data, {
    headers: { Authorization: `Bearer ${token}` },
  });

export const deleteEquipment = (id, token) =>
  api.delete(`/equipment/${id}`, {
    headers: { Authorization: `Bearer ${token}` },
  });

// -------- Loans --------
export const requestLoan = (data, token) =>
  api.post("/loans/", data, {
    headers: { Authorization: `Bearer ${token}` },
  });

export const approveLoan = (id, action, token) =>
  api.put(`/loans/${id}/approve`, { action }, {
    headers: { Authorization: `Bearer ${token}` },
  });

export const returnLoan = (id, token) =>
  api.put(`/loans/${id}/return`, {}, {
    headers: { Authorization: `Bearer ${token}` },
  });

export const getLoans = (token) =>
  api.get("/loans/", {
    headers: { Authorization: `Bearer ${token}` },
  });

// -------- Auth --------
export const loginUser = (email, password) =>
  api.post("/auth/login", { email, password });

export const registerUser = (data) => api.post("/auth/register", data);

export default api;
