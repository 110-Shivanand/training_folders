import axios from 'axios'

const BASE_URL = import.meta.env.VITE_API_URL || '/api/v1'

const api = axios.create({
  baseURL: BASE_URL,
  timeout: 15000,
  headers: { 'Content-Type': 'application/json' },
})

// ── Leaderboard ───────────────────────────────────────────────────────────────
export const getGlobalLeaderboard = (page = 1, pageSize = 50) =>
  api.get('/leaderboard', { params: { page, page_size: pageSize } }).then(r => r.data)

export const getRegionalLeaderboard = (region, page = 1, pageSize = 50) =>
  api.get(`/leaderboard/${region}`, { params: { page, page_size: pageSize } }).then(r => r.data)

// ── Suspicious Players ────────────────────────────────────────────────────────
export const getFlaggedPlayers = () =>
  api.get('/flagged-players').then(r => r.data)

// ── Matchmaking ───────────────────────────────────────────────────────────────
export const getMatchmaking = (region = null, excludeSuspicious = true) =>
  api.get('/matchmaking', {
    params: { region, exclude_suspicious: excludeSuspicious },
  }).then(r => r.data)

// ── Score Submission ──────────────────────────────────────────────────────────
export const submitScore = (payload) =>
  api.post('/submit-score', payload).then(r => r.data)

// ── Simulator ─────────────────────────────────────────────────────────────────
export const simulateMatch = (payload) =>
  api.post('/simulate-match', payload).then(r => r.data)

// ── Health ────────────────────────────────────────────────────────────────────
export const getHealth = () =>
  axios.get('/health').then(r => r.data)

export const getReady = () =>
  axios.get('/ready').then(r => r.data)

export default api
