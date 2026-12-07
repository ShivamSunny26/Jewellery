export const SHOP_NAME = 'Shree Om Jwellers'
export const SHOP_PHONE = '+91 8935823361'
export const SHOP_ADDRESS = ['------']

// Use only the number returned by the public Shop Settings API.
// Indian 10-digit mobile numbers are normalized to include country code 91.
export const normalizeWhatsAppNumber = (value) => {
  let digits = String(value || '').replace(/\D/g, '')
  if (digits.startsWith('00')) digits = digits.slice(2)
  if (digits.length === 11 && digits.startsWith('0')) digits = digits.slice(1)
  if (digits.length === 10) digits = `91${digits}`
  return digits.length >= 11 && digits.length <= 15 ? digits : ''
}

export const shopWhatsAppLink = (number, text) => {
  const digits = normalizeWhatsAppNumber(number)
  if (!digits) return ''
  return `https://wa.me/${digits}${text ? `?text=${encodeURIComponent(text)}` : ''}`
}

export const telLink = () => `tel:${SHOP_PHONE.replace(/\s/g, '')}`
