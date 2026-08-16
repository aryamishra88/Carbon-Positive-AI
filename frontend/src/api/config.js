/**
 * Frontend API Configuration and unified Fetch Helper
 * Handles development vs production environments dynamically.
 */

export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '';

/**
 * Returns full URL for a given API endpoint path.
 * In development without VITE_API_BASE_URL: uses relative URL (Vite proxy)
 * In production: uses VITE_API_BASE_URL or relative origin
 */
export function getApiUrl(path) {
  const cleanPath = path.startsWith('/') ? path : `/${path}`;
  if (API_BASE_URL) {
    let baseUrl = API_BASE_URL.trim().replace(/\/$/, '');
    if (!baseUrl.startsWith('http://') && !baseUrl.startsWith('https://') && !baseUrl.startsWith('/')) {
      baseUrl = `https://${baseUrl}`;
    }
    return `${baseUrl}${cleanPath}`;
  }
  return cleanPath;
}

/**
 * Robust fetch wrapper with automatic fallback between relative path and localhost:8000
 */
export async function apiFetch(path, options = {}) {
  const targetUrl = getApiUrl(path);

  try {
    const res = await fetch(targetUrl, options);
    return res;
  } catch (err) {
    // If relative fetch fails and no explicit base URL is set (e.g. direct dev access without proxy)
    if (!API_BASE_URL && !targetUrl.startsWith('http')) {
      const fallbackUrl = `http://localhost:8000${targetUrl}`;
      return await fetch(fallbackUrl, options);
    }
    throw err;
  }
}
