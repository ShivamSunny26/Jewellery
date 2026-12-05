import { createContext, useContext, useEffect, useState } from 'react'
import { api } from '../api.js'

const HomepageDataContext = createContext({
  data: { categories: [], categoryCollections: [], newestOrnaments: [], banners: [], rates: null, shopSettings: null },
  loading: true,
  error: null
})

export function HomepageDataProvider({ children }) {
  const [data, setData] = useState({
    categories: [],
    categoryCollections: [],
    newestOrnaments: [],
    banners: [],
    rates: null,
    shopSettings: null
  })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    let active = true

    const load = async () => {
      try {
        const homepage = await api.homepage()
        if (!active) return
        setData(homepage)
        setError(null)
      } catch (err) {
        if (active) setError(err.message || 'Could not load homepage data')
      } finally {
        if (active) setLoading(false)
      }
    }

    load()
    const refreshId = window.setInterval(load, 5 * 60 * 1000)
    return () => {
      active = false
      window.clearInterval(refreshId)
    }
  }, [])

  return (
    <HomepageDataContext.Provider value={{ data, loading, error }}>
      {children}
    </HomepageDataContext.Provider>
  )
}

export function useHomepageData() {
  return useContext(HomepageDataContext)
}
