import React from 'react'
import { Routes, Route } from 'react-router-dom'
import Navbar from './components/Navbar'
import Dashboard from './pages/Dashboard'
import Leaderboard from './pages/Leaderboard'
import SuspiciousPlayers from './pages/SuspiciousPlayers'
import Matchmaking from './pages/Matchmaking'

export default function App() {
  return (
    <div className="app-wrapper">
      <Navbar />
      <main className="container-fluid py-4">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/leaderboard" element={<Leaderboard />} />
          <Route path="/suspicious" element={<SuspiciousPlayers />} />
          <Route path="/matchmaking" element={<Matchmaking />} />
        </Routes>
      </main>
    </div>
  )
}
