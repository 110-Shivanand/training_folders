import React from 'react'

export default function StatCard({ title, value, icon, color = 'primary', subtitle }) {
  return (
    <div className={`card border-0 shadow-sm h-100`}>
      <div className="card-body d-flex align-items-center gap-3">
        <div className={`rounded-circle p-3 bg-${color} bg-opacity-10`}>
          <i className={`bi bi-${icon} fs-3 text-${color}`}></i>
        </div>
        <div>
          <div className="text-muted small">{title}</div>
          <div className="fs-3 fw-bold">{value ?? '—'}</div>
          {subtitle && <div className="text-muted small">{subtitle}</div>}
        </div>
      </div>
    </div>
  )
}
