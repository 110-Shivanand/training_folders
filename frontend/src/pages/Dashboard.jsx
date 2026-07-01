import React, { useState, useEffect, useCallback } from 'react'
import StatCard from '../components/StatCard'
import LoadingSpinner from '../components/LoadingSpinner'
import ErrorAlert from '../components/ErrorAlert'
import { getGlobalLeaderboard, getFlaggedPlayers, getMatchmaking, simulateMatch, getHealth } from '../services/api'

export default function Dashboard() {
  const [stats, setStats]       = useState(null)
  const [loading, setLoading]   = useState(true)
  const [error, setError]       = useState(null)
  const [simulating, setSimulating] = useState(false)
  const [simResult, setSimResult]   = useState(null)
  const [simForm, setSimForm] = useState({
    num_players: 10,
    num_matches_per_player: 8,
    regions: ['NA', 'EU', 'ASIA'],
  })

  const fetchStats = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const [lb, flagged, mm, health] = await Promise.allSettled([
        getGlobalLeaderboard(1, 1),
        getFlaggedPlayers(),
        getMatchmaking(),
        getHealth(),
      ])
      setStats({
        totalPlayers:  lb.value?.total             ?? 0,
        flaggedPlayers:flagged.value?.total         ?? 0,
        highRisk:      flagged.value?.high_risk      ?? 0,
        matchGroups:   mm.value?.total_groups_formed ?? 0,
        systemStatus:  health.value?.status          ?? 'unknown',
      })
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { fetchStats() }, [fetchStats])

  const handleSimulate = async (e) => {
    e.preventDefault()
    setSimulating(true)
    setSimResult(null)
    try {
      const result = await simulateMatch(simForm)
      setSimResult({ ...result, ok: true })
      await fetchStats()
    } catch (err) {
      setSimResult({ ok: false, error: err.response?.data?.detail || err.message })
    } finally {
      setSimulating(false)
    }
  }

  if (loading) return <LoadingSpinner message="Loading dashboard..." />
  if (error)   return <ErrorAlert message={error} onRetry={fetchStats} />

  return (
    <div>
      {/* Header */}
      <div className="d-flex justify-content-between align-items-center mb-4">
        <h2 className="fw-bold mb-0">
          <i className="bi bi-speedometer2 me-2 text-primary"></i>Dashboard
        </h2>
        <span className={`badge fs-6 ${stats?.systemStatus === 'healthy' ? 'bg-success' : 'bg-danger'}`}>
          <i className="bi bi-circle-fill me-1" style={{ fontSize: '0.5rem' }}></i>
          System {stats?.systemStatus}
        </span>
      </div>

      {/* Stat Cards */}
      <div className="row g-3 mb-4">
        <div className="col-sm-6 col-xl-3">
          <StatCard title="Ranked Players"  value={stats.totalPlayers}   icon="person-badge"        color="primary" subtitle="On leaderboard" />
        </div>
        <div className="col-sm-6 col-xl-3">
          <StatCard title="Flagged Players" value={stats.flaggedPlayers}  icon="flag"                color="warning" subtitle="Suspicious activity" />
        </div>
        <div className="col-sm-6 col-xl-3">
          <StatCard title="High Risk"       value={stats.highRisk}        icon="exclamation-triangle" color="danger"  subtitle="Require review" />
        </div>
        <div className="col-sm-6 col-xl-3">
          <StatCard title="Match Groups"    value={stats.matchGroups}     icon="people"              color="success" subtitle="Ready to play" />
        </div>
      </div>

      {/* Match Simulator Panel */}
      <div className="card shadow-sm border-0">
        <div className="card-header bg-dark text-white d-flex align-items-center justify-content-between">
          <div>
            <i className="bi bi-play-circle me-2"></i>
            <strong>Match Simulator</strong>
            <span className="text-muted ms-2 small">— Generate realistic match data instantly</span>
          </div>
          <span className="badge bg-secondary">Bulk insert</span>
        </div>

        <div className="card-body">
          {/* What this does — info box */}
          <div className="alert alert-info py-2 mb-3 small">
            <i className="bi bi-info-circle me-2"></i>
            Generates players across <strong>7 profiles</strong> (casual → pro + 3 cheater types),
            inserts matches, updates the leaderboard, and flags suspicious players — all in one transaction.
          </div>

          <form onSubmit={handleSimulate} className="row g-3 align-items-end">
            <div className="col-md-3">
              <label className="form-label fw-semibold">
                <i className="bi bi-person-plus me-1"></i>Players
              </label>
              <input
                type="number" className="form-control" min={2} max={200}
                value={simForm.num_players}
                onChange={e => setSimForm(f => ({ ...f, num_players: parseInt(e.target.value) || 2 }))}
              />
              <div className="form-text">2 – 200 players</div>
            </div>

            <div className="col-md-3">
              <label className="form-label fw-semibold">
                <i className="bi bi-controller me-1"></i>Matches per Player
              </label>
              <input
                type="number" className="form-control" min={1} max={50}
                value={simForm.num_matches_per_player}
                onChange={e => setSimForm(f => ({ ...f, num_matches_per_player: parseInt(e.target.value) || 1 }))}
              />
              <div className="form-text">1 – 50 matches</div>
            </div>

            <div className="col-md-4">
              <label className="form-label fw-semibold">
                <i className="bi bi-globe me-1"></i>Regions
              </label>
              <input
                type="text" className="form-control"
                value={simForm.regions.join(', ')}
                onChange={e => setSimForm(f => ({
                  ...f,
                  regions: e.target.value.split(',').map(r => r.trim().toUpperCase()).filter(Boolean)
                }))}
                placeholder="NA, EU, ASIA, SA, OCE"
              />
              <div className="form-text">Comma-separated region codes</div>
            </div>

            <div className="col-md-2">
              <button type="submit" className="btn btn-warning w-100 fw-semibold" disabled={simulating}>
                {simulating
                  ? <><span className="spinner-border spinner-border-sm me-1"></span>Running...</>
                  : <><i className="bi bi-play-fill me-1"></i>Simulate</>}
              </button>
            </div>
          </form>

          {/* Profile reference */}
          <div className="mt-3 pt-3 border-top">
            <div className="small text-muted mb-2 fw-semibold">Player profiles used:</div>
            <div className="d-flex flex-wrap gap-2">
              {[
                { label: 'Casual',   color: 'secondary', pct: '25%', icon: 'emoji-smile' },
                { label: 'Average',  color: 'primary',   pct: '30%', icon: 'person' },
                { label: 'Skilled',  color: 'info',      pct: '20%', icon: 'star' },
                { label: 'Pro',      color: 'success',   pct: '15%', icon: 'trophy' },
                { label: '⚠ Cheater SPM',     color: 'danger',  pct: '4%',  icon: 'exclamation-triangle' },
                { label: '⚠ Godmode',         color: 'danger',  pct: '4%',  icon: 'shield-x' },
                { label: '⚠ Speed Hack',      color: 'danger',  pct: '2%',  icon: 'lightning' },
              ].map(p => (
                <span key={p.label} className={`badge bg-${p.color} bg-opacity-${p.color === 'danger' ? '100' : '75'} text-${p.color === 'secondary' ? 'white' : p.color === 'primary' || p.color === 'danger' || p.color === 'success' ? 'white' : 'dark'}`}
                  style={{ fontSize: '0.75rem' }}>
                  <i className={`bi bi-${p.icon} me-1`}></i>
                  {p.label} ({p.pct})
                </span>
              ))}
            </div>
          </div>

          {/* Result banner */}
          {simResult && (
            <div className={`alert mt-3 mb-0 ${simResult.ok ? 'alert-success' : 'alert-danger'}`}>
              {simResult.ok ? (
                <div>
                  <div className="fw-bold mb-2">
                    <i className="bi bi-check-circle-fill me-2"></i>
                    Simulation complete!
                  </div>
                  <div className="row g-2">
                    <div className="col-auto">
                      <span className="badge bg-success fs-6">
                        <i className="bi bi-controller me-1"></i>
                        {simResult.total_matches_created} matches
                      </span>
                    </div>
                    <div className="col-auto">
                      <span className="badge bg-primary fs-6">
                        <i className="bi bi-people me-1"></i>
                        {simResult.total_players_created} players
                      </span>
                    </div>
                    <div className="col-auto">
                      <span className={`badge fs-6 ${simResult.players_flagged > 0 ? 'bg-danger' : 'bg-secondary'}`}>
                        <i className="bi bi-flag me-1"></i>
                        {simResult.players_flagged} flagged
                      </span>
                    </div>
                    <div className="col-auto">
                      <span className="badge bg-warning text-dark fs-6">
                        <i className="bi bi-bar-chart me-1"></i>
                        leaderboard updated
                      </span>
                    </div>
                  </div>
                  <div className="mt-2 text-muted small">{simResult.message}</div>
                </div>
              ) : (
                <div>
                  <i className="bi bi-x-circle-fill me-2"></i>
                  <strong>Simulation failed:</strong> {simResult.error}
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
