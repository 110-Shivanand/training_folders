import React from 'react'

const RISK_MAP = {
  high:   { bg: 'danger',  label: 'High Risk' },
  medium: { bg: 'warning text-dark', label: 'Medium' },
  low:    { bg: 'success', label: 'Low' },
}

export default function RiskBadge({ level }) {
  const cfg = RISK_MAP[level?.toLowerCase()] || { bg: 'secondary', label: level }
  return (
    <span className={`badge bg-${cfg.bg}`}>{cfg.label}</span>
  )
}
