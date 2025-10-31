import { jwtDecode } from "jwt-decode";

export const getToken = () => localStorage.getItem("token");

export const getUserFromToken = () => {
  const token = getToken();
  if (!token) return null;
  try {
    return jwtDecode(token);
  } catch (err) {
    console.error("Invalid token:", err);
    return null;
  }
};

export const isLoggedIn = () => !!getToken();

export const logoutUser = () => {
  localStorage.removeItem("token");
  window.location.href = "/login";
};
