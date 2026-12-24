/**
 * EXORCAN API client.
 * Backend endpoints will be added only after the collector and data contract are verified.
 * No mock data or silent fallback is provided here.
 */
export class ApiError extends Error {
  constructor(message, status = 0) { super(message); this.name = "ApiError"; this.status = status; }
}
export async function request(path, options = {}) {
  const response = await fetch(path, { ...options, headers: { "Accept":"application/json", ...(options.headers || {}) } });
  if (!response.ok) throw new ApiError(`API request failed: HTTP ${response.status}`, response.status);
  return response.json();
}
