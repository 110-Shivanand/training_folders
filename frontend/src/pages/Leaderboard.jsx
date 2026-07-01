import React, { useState, useEffect, useCallback } from 'react'
import { getGlobalLeaderboard, getRegionalLeaderboard } from '../services/api'
import LoadingSpinner from '../components/LoadingSpinner'
import ErrorAlert from '../components/ErrorAlert'

const REGIONS = ['Global', 'NA', 'EU', 'ASIA', 'SA', 'OCE', 'ME']

function RankBadge({ rank }) {
  if (rank === 1) return <span className="fs-5">🥇</span>
  if (rank === 2) return <span className="fs-5">🥈</span>
  if (rank === 3) return <span className="fs-5">🥉</span>
  return <span className="text-muted fw-bold">#{rank}</span>
}

export default function Leaderboard() {
  const [region, setRegion] = useState('Global')
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [page, setPage] = useState(1)

  const fetchData = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const result = region === 'Global'
        ? await getGlobalLeaderboard(page, 20)
        : await getRegionalLeaderboard(region, page, 20)
      setData(result)
    } catch (e) {
      setError(e.response?.data?.detail || e.message)
    } finally {
      setLoading(false)
    }
  }, [region, page])

  useEffect(() => { fetchData() }, [fetchData])
  useEffect(() => { setPage(1) }, [region])

  const totalPages = data ? Math.ceil(data.total / 20) : 1

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <h2 className="fw-bold mb-0">
          <i className="bi bi-trophy me-2 text-warning"></i>Leaderboard
        </h2>
        <button className="btn btn-outline-secondary btn-sm" onClick={fetchData}>
          <i className="bi bi-arrow-clockwise me-1"></i>Refresh
        </button>
      </div>

      {/* Region selector */}
      <div className="btn-group mb-4 flex-wrap" role="group" aria-label="Region selector">
        {REGIONS.map(r => (
          <button
            key={r}
            type="button"
            className={`btn btn-sm ${region === r ? 'btn-primary' : 'btn-outline-primary'}`}
            onClick={() => setRegion(r)}
          >
            {r}
          </button>
        ))}
      </div>

      {loading && <LoadingSpinner message="Loading leaderboard..." />}
      {error && <ErrorAlert message={error} onRetry={fetchData} />}

      {!loading && !error && data && (
        <>
          <div className="card border-0 shadow-sm">
            <div className="card-header bg-dark text-white d-flex justify-content-between">
              <span><i className="bi bi-bar-chart me-2"></i>{region} Rankings</span>
              <span className="text-muted small">{data.total} players ranked</span>
            </div>
            <div className="table-responsive">
              <table className="table table-hover align-middle mb-0">
                <thead className="table-light">
                  <tr>
                    <th>Rank</th>
                    <th>Player</th>
                    <th>Region</th>
                    <th className="text-end">Composite Score</th>
                    <th className="text-end">Total Score</th>
                    <th className="text-end">K/D Ratio</th>
                    <th className="text-end">Deaths</th>
                    <th className="text-end">Consistency</th>
                    <th className="text-end">Matches</th>
                  </tr>
                </thead>
                <tbody>
                  {data.entries.length === 0 ? (
                    <tr>
                      <td colSpan={9} className="text-center text-muted py-5">
                        No ranked players yet. Run the simulator to generate data.
                      </td>
                    </tr>
                  ) : data.entries.map(entry => (
                    <tr key={entry.player_id}>
                      <td><RankBadge rank={entry.rank} /></td>
                      <td className="fw-semibold">{entry.username}</td>
                      <td><span className="badge bg-secondary">{entry.region}</span></td>
                      <td className="text-end fw-bold text-primary">{entry.composite_score?.toFixed(1)}</td>
                      <td className="text-end">{entry.total_score?.toLocaleString()}</td>
                      <td className="text-end">{entry.avg_kd_ratio?.toFixed(2)}</td>
                      <td className="text-end text-danger">{entry.total_deaths}</td>
                      <td className="text-end">
                        <div className="progress" style={{ height: '6px', minWidth: '60px' }}>
                          <div
                            className="progress-bar bg-success"
                            style={{ width: `${(entry.consistency_score * 100).toFixed(0)}%` }}
                          ></div>
                        </div>
                        <small className="text-muted">{(entry.consistency_score * 100).toFixed(0)}%</small>
                      </td>
                      <td className="text-end">{entry.match_count}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Pagination */}
          {totalPages > 1 && (
            <nav className="mt-3">
              <ul className="pagination justify-content-center">
                <li className={`page-item ${page === 1 ? 'disabled' : ''}`}>
                  <button className="page-link" onClick={() => setPage(p => p - 1)}>Previous</button>
                </li>
                <li className="page-item disabled">
                  <span className="page-link">Page {page} of {totalPages}</span>
                </li>
                <li className={`page-item ${page >= totalPages ? 'disabled' : ''}`}>
                  <button className="page-link" onClick={() => setPage(p => p + 1)}>Next</button>
                </li>
              </ul>
            </nav>
          )}
        </>
      )}
    </div>
  )
}
