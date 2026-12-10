import { useEffect, useState } from 'react'
import { api } from '../api.js'

const WISHLIST_KEY = 'soj.wishlist'
const RECENT_KEY = 'soj.recent'
const SESSION_KEY = 'soj_recommendation_session'
const MAX_RECENT = 5

const listeners = new Set()

// One anonymous browser-session ID is shared by all customer interaction surfaces.
export function getRecommendationSessionId() {
  try {
    let value = sessionStorage.getItem(SESSION_KEY)
    if (!value) {
      value = typeof crypto !== 'undefined' && crypto.randomUUID
        ? crypto.randomUUID().replace(/-/g, '')
        : 'soj_' + Math.random().toString(36).slice(2) + Date.now().toString(36)
      sessionStorage.setItem(SESSION_KEY, value)
    }
    return value
  } catch {
    // Storage can be unavailable in privacy-restricted browser contexts.
    return 'soj_' + Math.random().toString(36).slice(2) + Date.now().toString(36)
  }
}

function read(key, fallback) {
  try {
    const raw = localStorage.getItem(key)
    return raw ? JSON.parse(raw) : fallback
  } catch {
    return fallback
  }
}

function write(key, value) {
  try {
    localStorage.setItem(key, JSON.stringify(value))
  } catch {
    /* storage full or unavailable */
  }
  listeners.forEach((fn) => fn())
}

export function subscribe(fn) {
  listeners.add(fn)
  return () => listeners.delete(fn)
}

export function getWishlist() {
  const value = read(WISHLIST_KEY, [])
  return Array.isArray(value) ? value : []
}

export function isWishlisted(id) {
  return getWishlist().some((w) => w.id === id)
}

export function toggleWishlist(item) {
  const list = getWishlist()
  const exists = list.some((w) => w.id === item.id)
  const next = exists ? list.filter((w) => w.id !== item.id) : [{ ...item }, ...list]
  write(WISHLIST_KEY, next.slice(0, 100))

  // Track centrally so cards, detail pages and future wishlist controls behave alike.
  if (Number.isInteger(Number(item.id)) && Number(item.id) > 0) {
    api.trackEvent({
      ornament_id: Number(item.id),
      event_type: exists ? 'wishlist_remove' : 'wishlist_add',
      session_id: getRecommendationSessionId()
    }).catch(() => {
      // Analytics must never block a local wishlist action.
    })
  }
  return !exists
}

export function getRecent() {
  const recent = read(RECENT_KEY, [])
  return Array.isArray(recent) ? recent.slice(0, MAX_RECENT) : []
}

export function removeRecent(id) {
  const next = getRecent().filter((item) => item.id !== id)
  write(RECENT_KEY, next)
  return next
}

export function pushRecent(item) {
  const next = [{ ...item, seen_at: Date.now() }, ...getRecent().filter((r) => r.id !== item.id)]
  write(RECENT_KEY, next.slice(0, MAX_RECENT))
}

export function useWishlist() {
  const [list, setList] = useState(getWishlist)
  useEffect(() => subscribe(() => setList(getWishlist())), [])
  return {
    list,
    has: (id) => list.some((w) => w.id === id),
    toggle: (item) => toggleWishlist(item)
  }
}
