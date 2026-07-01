import React from 'react'

export default function ErrorAlert({ message, onRetry }) {
  return (
    <div className="alert alert-danger d-flex align-items-center gap-2" role="alert">
      <i className="bi bi-exclamation-octagon-fill fs-5"></i>
      <div className="flex-grow-1">
        <strong>Error:</strong> {message}
      </div>
      {onRetry && (
        <button className="btn btn-sm btn-outline-danger" onClick={onRetry}>
          <i className="bi bi-arrow-clockwise me-1"></i>Retry
        </button>
      )}
    </div>
  )
}
