import React, { useState, useEffect, useCallback } from 'react'
import { getMatchmaking } from '../services/api'
import LoadingSpinner from '../components/LoadingSpinner'
import ErrorAlert from '../components/ErrorAlert'

const REGIONS = ['All', 'NA', 'EU', 'ASIA', 'SA', 'OCE']

function DevicePills({ dist }) {
  const colors = { PC: 'primary', Console: 'success', Mobile: 'warning' }
  return (
    <div className="d-flex gap-1 flex-wrap">
      {Object.entries(dist).map(([dev, count]) => (
        <span key={dev} className={`badge bg-${colors[dev] || 'secondary'}`}>{dev}: {count}</span>
      ))}
    </div>
  )
}

export default function Matchmaking() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [region, setRegion] = useState('All')
  const [excludeSuspicious, setExcludeSuspicious] = useState(true)
  const [expandedGroup, setExpandedGroup] = useState(null)

  const fetchData = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const result = await getMatchmaking(region === 'All' ? null : region, excludeSuspicious)
      setData(result)
    } catch (e) {
      setError(e.response?.data?.detail || e.message)
    } finally {
      setLoading(false)
    }
  }, [region, excludeSuspicious])

  useEffect(() => { fetchData() }, [fetchData])

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <h2 className="fw-bold mb-0">
          <i className="bi bi-people me-2 text-success"></i>Matchmaking Groups
        </h2>
        <button className="btn btn-outline-secondary btn-sm" onClick={fetchData}>
          <i className="bi bi-arrow-clockwise me-1"></i>Refresh
        </button>
      </div>

      {/* Controls */}
      <div className="d-flex flex-wrap gap-3 align-items-center mb-4">
        <div className="btn-group" role="group">
          {REGIONS.map(r => (
            <button
              key={r}
              type="button"
              className={`btn btn-sm ${region === r ? 'btn-success' : 'btn-outline-success'}`}
              onClick={() => setRegion(r)}
            >
              {r}
            </button>
          ))}
        </div>
        <div className="form-check form-switch ms-2">
          <input
            className="form-check-input" type="checkbox" id="excludeSuspicious"
            checked={excludeSuspicious}
            onChange={e => setExcludeSuspicious(e.target.checked)}
          />
          <label className="form-check-label" htmlFor="excludeSuspicious">
            Exclude suspicious players
          </label>
        </div>
      </div>

      {/* Summary */}
      {data && (
        <div className="row g-3 mb-4">
          {[
            { label: 'Players Queued', val: data.total_players_queued, icon: 'person', color: 'primary' },
            { label: 'Groups Formed', val: data.total_groups_formed, icon: 'people', color: 'success' },
            { label: 'Unmatched', val: data.unmatched_players, icon: 'person-x', color: 'warning' },
          ].map(({ label, val, icon, color }) => (
            <div key={label} className="col-sm-4">
              <div className="card border-0 shadow-sm text-center py-3">
                <i className={`bi bi-${icon} fs-3 text-${color}`}></i>
                <div className="fs-2 fw-bold">{val}</div>
                <div className="text-muted small">{label}</div>
              </div>
            </div>
          ))}
        </div>
      )}

      {loading && <LoadingSpinner message="Computing matchmaking groups..." />}
      {error && <ErrorAlert message={error} onRetry={fetchData} />}

      {!loading && !error && data && (
        <div className="row g-3">
          {data.groups.length === 0 ? (
            <div className="col">
              <div className="alert alert-info">
                <i className="bi bi-info-circle me-2"></i>
                No groups formed. Run the simulator on the Dashboard to populate players.
              </div>
            </div>
          ) : data.groups.map((group) => (
            <div key={group.group_id} className="col-md-6 col-xl-4">
              <div className={`card border-0 shadow-sm h-100 ${group.is_mixed_region ? 'border-start border-warning border-3' : ''}`}>
                <div className="card-header d-flex justify-content-between align-items-center">
                  <span className="fw-bold">
                    <i className="bi bi-people-fill me-2 text-success"></i>
                    Group #{group.group_id}
                  </span>
                  {group.is_mixed_region && (
                    <span className="badge bg-warning text-dark">Mixed Region</span>
                  )}
                </div>
                <div className="card-body">
                  <div className="row g-2 mb-3">
                    <div className="col-6">
                      <small className="text-muted">Avg MMR</small>
                      <div className="fw-bold">{group.avg_mmr.toFixed(0)}</div>
                    </div>
                    <div className="col-6">
                      <small className="text-muted">MMR Range</small>
                      <div className="fw-bold">±{(group.mmr_range / 2).toFixed(0)}</div>
                    </div>
                    <div className="col-6">
                      <small className="text-muted">Avg Ping</small>
                      <div className="fw-bold">{group.avg_ping.toFixed(0)} ms</div>
                    </div>
                    <div className="col-6">
                      <small className="text-muted">Size</small>
                      <div className="fw-bold">{group.group_size} players</div>
                    </div>
                  </div>
                  <DevicePills dist={group.device_distribution} />
                </div>
                <div className="card-footer bg-transparent">
                  <button
                    className="btn btn-sm btn-outline-secondary w-100"
                    onClick={() => setExpandedGroup(expandedGroup === group.group_id ? null : group.group_id)}
                  >
                    <i className={`bi bi-chevron-${expandedGroup === group.group_id ? 'up' : 'down'} me-1`}></i>
                    {expandedGroup === group.group_id ? 'Hide' : 'Show'} Players
                  </button>
                  {expandedGroup === group.group_id && (
                    <ul className="list-unstyled mt-2 mb-0">
                      {group.players.map(p => (
                        <li key={p.player_id} className="d-flex justify-content-between align-items-center py-1 border-bottom">
                          <span className="small fw-semibold">{p.username}</span>
                          <div className="d-flex gap-2 align-items-center">
                            <span className="badge bg-light text-dark">{p.region}</span>
                            <span className="small text-muted">MMR {p.mmr.toFixed(0)}</span>
                          </div>
                        </li>
                      ))}
                    </ul>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
