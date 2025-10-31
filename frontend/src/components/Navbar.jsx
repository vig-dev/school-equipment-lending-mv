import React from "react";
import { Link, useNavigate } from "react-router-dom";
import { getUserFromToken, logoutUser } from "../services/auth";

function Navbar() {
  const navigate = useNavigate();
  const user = getUserFromToken();

  return (
    <nav className="navbar navbar-expand-lg navbar-dark bg-dark shadow-sm">
      <div className="container-fluid px-4">
        <Link className="navbar-brand fw-bold" to="/">
            School Equipment Lending Portal
        </Link>
        <div className="d-flex align-items-center">
          {user && (
            <span className="text-white me-3 small">
              Hello, <strong>{user.name}</strong> ({user.role})
            </span>
          )}
          {user ? (
            <button
              className="btn btn-outline-light btn-sm"
              onClick={logoutUser}
            >
              Logout
            </button>
          ) : (
            <>
              <Link
                className="btn btn-outline-light btn-sm me-2"
                to="/login"
              >
                Login
              </Link>
              <Link className="btn btn-success btn-sm" to="/register">
                Register
              </Link>
            </>
          )}
        </div>
      </div>
    </nav>
  );
}

export default Navbar;
