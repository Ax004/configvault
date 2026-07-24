export const getBrandInitial = (brand) => {
  if (!brand) return '?'
  const initial = brand.charAt(0).toUpperCase()
  if (/[A-Z]/.test(initial)) {
    return initial
  }
  return '?'
}

export const getBrandLabel = (brand) => {
  const labels = {
    cisco: 'Cisco',
    huawei: 'Huawei',
    h3c: 'H3C',
    juniper: 'Juniper',
    ruijie: 'Ruijie'
  }
  return labels[brand] || brand
}

export const getBrandClass = (brand) => {
  if (!brand) return 'brand-default'
  const brandLower = brand.toLowerCase()
  if (brandLower.includes('cisco')) return 'brand-cisco'
  if (brandLower.includes('huawei') || brandLower.includes('hw')) return 'brand-huawei'
  if (brandLower.includes('h3c') || brandLower.includes('hp')) return 'brand-h3c'
  if (brandLower.includes('juniper')) return 'brand-juniper'
  if (brandLower.includes('ruijie') || brandLower.includes('rj')) return 'brand-ruijie'
  return 'brand-default'
}