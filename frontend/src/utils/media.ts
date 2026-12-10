export function getMediaUrl(path?: string | null): string {
  if (!path) return ''
  if (path.startsWith('http://') || path.startsWith('https://') || path.startsWith('data:')) {
    return path
  }
  const cleanPath = path.startsWith('/') ? path : `/${path}`
  if (typeof window !== 'undefined') {
    return `${window.location.protocol}//${window.location.hostname}:8000${cleanPath}`
  }
  return `http://localhost:8000${cleanPath}`
}
