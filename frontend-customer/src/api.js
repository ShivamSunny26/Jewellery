const API = import.meta.env.VITE_API_URL
  || (import.meta.env.PROD
    ? 'https://jewellery-ctnt.onrender.com/api/v1'
    : '/api/v1')

const API_ROOT = API.replace(/\/api\/v1\/?$/, '')
const GRAPHQL_URL = `${API_ROOT}/graphql`

async function graphqlRequest(query) {
  const response = await fetch(GRAPHQL_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query })
  })
  const result = await response.json().catch(() => ({}))
  if (!response.ok || result.errors?.length) {
    throw new Error(result.errors?.[0]?.message || 'GraphQL request failed')
  }
  return result.data
}

async function request(path, options = {}) {
  const res = await fetch(`${API}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options
  })
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(body.detail || body.error?.message || 'Request failed')
  }
  if (res.status === 204) return null
  return res.json()
}

function qs(params = {}) {
  const entries = Object.entries(params).filter(
    ([, v]) => v !== undefined && v !== null && v !== ''
  )
  if (!entries.length) return ''
  return `?${entries
    .map(([k, v]) => `${encodeURIComponent(k)}=${encodeURIComponent(v)}`)
    .join('&')}`
}

const HOMEPAGE_QUERY = `
  query CustomerHomepage {
    homepage(newestOrnamentsLimit: 10) {
      categories { id name slug }
      categoryCollections {
        category { id name slug }
        ornaments { id name category purity approxWeightGrams thumbnailUrl }
      }
      newestOrnaments {
        id name category purity approxWeightGrams thumbnailUrl
      }
      banners {
        id title subtitle buttonText buttonLink imageUrl displayOrder
      }
      currentRates {
        gold { rateValue unit purityReference updatedAt }
        silver { rateValue unit purityReference updatedAt }
      }
      shopSettings {
        whatsappNumber whatsappEnabled shopAddress mapsUrl addressEnabled mapEnabled
      }
    }
  }
`

function normalizeHomepage(homepage) {
  const toRate = (rate) => rate ? {
    rate_value: rate.rateValue,
    unit: rate.unit,
    purity_reference: rate.purityReference,
    updated_at: rate.updatedAt
  } : null

  const shop = homepage.shopSettings
  return {
    categories: homepage.categories || [],
    categoryCollections: (homepage.categoryCollections || []).map(collection => ({
      category: collection.category,
      ornaments: (collection.ornaments || []).map(item => ({
        id: item.id,
        name: item.name,
        category: item.category,
        purity: item.purity,
        approx_weight_grams: item.approxWeightGrams,
        thumbnail_url: item.thumbnailUrl
      }))
    })),
    newestOrnaments: (homepage.newestOrnaments || []).map(item => ({
      id: item.id,
      name: item.name,
      category: item.category,
      purity: item.purity,
      approx_weight_grams: item.approxWeightGrams,
      thumbnail_url: item.thumbnailUrl
    })),
    banners: (homepage.banners || []).map(item => ({
      id: item.id,
      title: item.title,
      subtitle: item.subtitle,
      button_text: item.buttonText,
      button_link: item.buttonLink,
      image_url: item.imageUrl,
      display_order: item.displayOrder
    })),
    rates: {
      gold: toRate(homepage.currentRates?.gold),
      silver: toRate(homepage.currentRates?.silver)
    },
    shopSettings: shop ? {
      whatsapp_number: shop.whatsappNumber,
      whatsapp_enabled: shop.whatsappEnabled,
      shop_address: shop.shopAddress,
      maps_url: shop.mapsUrl,
      address_enabled: shop.addressEnabled,
      map_enabled: shop.mapEnabled
    } : null
  }
}

export const api = {
  homepage: async () => {
    const data = await graphqlRequest(HOMEPAGE_QUERY)
    if (!data?.homepage) throw new Error('GraphQL returned no homepage data')
    return normalizeHomepage(data.homepage)
  },
  categories: () => request('/categories'),
  banners: () => request('/banners'),
  ornaments: (params = {}) => request(`/ornaments${qs(params)}`),
  purities: () => request('/ornaments/purities'),
  ornament: (id) => request(`/ornaments/${id}`),
  rates: () => request('/rates/current'),
  // Settings are editable in Admin, so always read the latest public value.
  shopSettings: () => request('/shop-settings', { cache: 'no-store' }),
  rateHistory: (days = 30) => request(`/rates/history${qs({ days })}`),
  trending: (limit = 8) => request('/recommendations/trending?limit=' + limit),
  occasions: () => request('/recommendations/occasions'),
  occasionProducts: (slug, limit = 8) => request('/recommendations/occasions/' + encodeURIComponent(slug) + '?limit=' + limit),
  trackEvent: (payload) => request('/tracking/events', { method: 'POST', body: JSON.stringify(payload) }),
  enquiry: (payload) =>
    request('/enquiries', { method: 'POST', body: JSON.stringify(payload) })
}
