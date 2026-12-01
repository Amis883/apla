// Small client for the FastAPI backend at /api.
const TOKEN_KEY = "apla_token";

export function getToken() {
  try { return localStorage.getItem(TOKEN_KEY); } catch { return null; }
}
export function setToken(t) {
  try { t ? localStorage.setItem(TOKEN_KEY, t) : localStorage.removeItem(TOKEN_KEY); } catch { /* private mode */ }
}

let onUnauthorized = () => {};
export function setUnauthorizedHandler(fn) { onUnauthorized = fn; }

export class ApiError extends Error {
  constructor(message, status) { super(message); this.status = status; }
}

export async function api(path, { method = "GET", json, body, raw = false } = {}) {
  const headers = {};
  const token = getToken();
  if (token) headers.Authorization = "Bearer " + token;
  if (json !== undefined) { headers["Content-Type"] = "application/json"; body = JSON.stringify(json); }
  let res;
  try { res = await fetch("/api" + path, { method, headers, body }); }
  catch { throw new ApiError("Cannot reach the server. Check your connection.", 0); }
  if (res.status === 401 && token) { onUnauthorized(); throw new ApiError("Your session expired. Please sign in again.", 401); }
  if (!res.ok) {
    let detail = "";
    try {
      const j = await res.json();
      detail = Array.isArray(j.detail) ? j.detail.map((d) => d.msg).join(", ") : j.detail;
    } catch { /* not JSON */ }
    throw new ApiError(detail || "Something went wrong.", res.status);
  }
  return raw ? res : res.json();
}

export async function downloadFile(path, filename) {
  const res = await api(path, { raw: true });
  const url = URL.createObjectURL(await res.blob());
  const a = document.createElement("a");
  a.href = url; a.download = filename;
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 2000);
}
