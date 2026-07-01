import React, { useState, useEffect, useCallback } from 'react'
import { getFlaggedPlayers } from '../services/api'
import RiskBadge from '../components/RiskBadge'
import LoadingSpinner from '../components/LoadingSpinner'
import ErrorAlert from '../components/ErrorAlert'

export default function SuspiciousPlayers() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [filter, setFilter] = useState('all')

  const fetchData = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const result = await getFlaggedPlayers()
      setData(result)
    } catch (e) {
      setError(e.response?.data?.detail || e.message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { fetchData() }, [fetchData])

  const filtered = data?.players?.filter(p =>
    filter === 'all' || p.risk_level === filter
  ) ?? []

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <h2 className="fw-bold mb-0">
          <i className="bi bi-exclamation-triangle me-2 text-danger"></i>Suspicious Players
        </h2>
        <button className="btn btn-outline-secondary btn-sm" onClick={fetchData}>
          <i className="bi bi-arrow-clockwise me-1"></i>Refresh
        </button>
      </div>

      {/* Summary cards */}
      {data && (
        <div className="row g-3 mb-4">
          {[
            { label: 'Total Flagged', val: data.total, color: 'secondary', icon: 'flag' },
            { label: 'High Risk', val: data.high_risk, color: 'danger', icon: 'exclamation-octagon' },
            { label: 'Medium Risk', val: data.medium_risk, color: 'warning', icon: 'exclamation-triangle' },
            { label: 'Low Risk', val: data.low_risk, color: 'success', icon: 'info-circle' },
          ].map(({ label, val, color, icon }) => (
            <div key={label} className="col-6 col-xl-3">
              <div className={`card border-${color} border-2 shadow-sm`}>
                <div className="card-body text-center py-3">
                  <i className={`bi bi-${icon} fs-3 text-${color}`}></i>
                  <div className="fs-2 fw-bold mt-1">{val}</div>
                  <div className="text-muted small">{label}</div>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Filter */}
      <div className="btn-group mb-3" role="group">
        {['all', 'high', 'medium', 'low'].map(f => (
          <button
            key={f}
            type="button"
            className={`btn btn-sm ${filter === f ? 'btn-dark' : 'btn-outline-dark'}`}
            onClick={() => setFilter(f)}
          >
            {f.charAt(0).toUpperCase() + f.slice(1)}
          </button>
        ))}
      </div>

      {loading && <LoadingSpinner message="Loading suspicious players..." />}
      {error && <ErrorAlert message={error} onRetry={fetchData} />}

      {!loading && !error && (
        <div className="card border-0 shadow-sm">
          <div className="table-responsive">
            <table className="table table-hover align-middle mb-0">
              <thead className="table-dark">
                <tr>
                  <th>Player</th>
                  <th>Region</th>
                  <th>Risk</th>
                  <th>Rule</th>
                  <th>Reason</th>
                  <th className="text-end">SPM</th>
                  <th className="text-end">K / D</th>
                  <th className="text-end">Duration (s)</th>
                  <th className="text-end">Flags</th>
                  <th>Flagged At</th>
                </tr>
              </thead>
              <tbody>
                {filtered.length === 0 ? (
                  <tr>
                    <td colSpan={10} className="text-center text-muted py-5">
                      No flagged players found. Run the simulator to generate data.
                    </td>
                  </tr>
                ) : filtered.map((p, i) => (
                  <tr key={i}>
                    <td className="fw-semibold">{p.username}</td>
                    <td><span className="badge bg-secondary">{p.region}</span></td>
                    <td><RiskBadge level={p.risk_level} /></td>
                    <td><code className="small">{p.rule_triggered}</code></td>
                    <td className="text-muted small" style={{ maxWidth: 250 }}>{p.reason}</td>
                    <td className="text-end">{p.score_per_minute?.toFixed(1) ?? '—'}</td>
                    <td className="text-end">{p.kills ?? '—'} / {p.deaths ?? '—'}</td>
                    <td className="text-end">{p.match_duration_seconds ?? '—'}</td>
                    <td className="text-end">
                      <span className={`badge ${p.flag_count >= 3 ? 'bg-danger' : 'bg-secondary'}`}>{p.flag_count}</span>
                    </td>
                    <td className="small text-muted">
                      {new Date(p.flagged_at).toLocaleString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      <div className="alert alert-info mt-4">
        <i className="bi bi-info-circle me-2"></i>
        <strong>Note:</strong> Flagged players are not automatically banned. This data is for operator review only.
      </div>
    </div>
  )
}
