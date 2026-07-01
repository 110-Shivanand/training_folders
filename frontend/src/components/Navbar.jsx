import React from 'react'
import { NavLink } from 'react-router-dom'

export default function Navbar() {
  return (
    <nav className="navbar navbar-expand-lg navbar-dark bg-dark px-4 shadow-sm">
      <NavLink className="navbar-brand fw-bold" to="/">
        <i className="bi bi-controller me-2 text-warning"></i>
        Game Ops System
      </NavLink>
      <button
        className="navbar-toggler"
        type="button"
        data-bs-toggle="collapse"
        data-bs-target="#navMenu"
        aria-controls="navMenu"
        aria-expanded="false"
        aria-label="Toggle navigation"
      >
        <span className="navbar-toggler-icon"></span>
      </button>
      <div className="collapse navbar-collapse" id="navMenu">
        <ul className="navbar-nav ms-auto gap-1">
          <li className="nav-item">
            <NavLink className={({ isActive }) => `nav-link ${isActive ? 'active fw-semibold' : ''}`} to="/">
              <i className="bi bi-speedometer2 me-1"></i>Dashboard
            </NavLink>
          </li>
          <li className="nav-item">
            <NavLink className={({ isActive }) => `nav-link ${isActive ? 'active fw-semibold' : ''}`} to="/leaderboard">
              <i className="bi bi-trophy me-1"></i>Leaderboard
            </NavLink>
          </li>
          <li className="nav-item">
            <NavLink className={({ isActive }) => `nav-link ${isActive ? 'active fw-semibold' : ''}`} to="/suspicious">
              <i className="bi bi-exclamation-triangle me-1"></i>Suspicious
            </NavLink>
          </li>
          <li className="nav-item">
            <NavLink className={({ isActive }) => `nav-link ${isActive ? 'active fw-semibold' : ''}`} to="/matchmaking">
              <i className="bi bi-people me-1"></i>Matchmaking
            </NavLink>
          </li>
        </ul>
      </div>
    </nav>
  )
}
