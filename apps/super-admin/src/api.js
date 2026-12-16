const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';
const KEY = 'peopleflow_super_admin_token';
export const adminAuth = {
  token: () => localStorage.getItem(KEY),
  save: value => localStorage.setItem(KEY, value),
  clear: () => localStorage.removeItem(KEY),
};
export async function adminRequest(path, options = {}) {
  const headers = { ...(options.body ? {'Content-Type':'application/json'} : {}), ...(adminAuth.token() ? {Authorization:'Bearer '+adminAuth.token()} : {}), ...options.headers };
  const response = await fetch(API_BASE + path, {...options, headers});
  const data = response.status === 204 ? null : await response.json().catch(()=>null);
  if (!response.ok) throw new Error(data?.detail || 'Request failed ('+response.status+')');
  return data;
}
export async function adminLogin(email,password) {
  const result = await adminRequest('/auth/login',{method:'POST',body:JSON.stringify({email,password})});
  adminAuth.save(result.access_token);
  const user = await adminRequest('/auth/me');
  if (user.role !== 'super_admin') { adminAuth.clear(); throw new Error('This account does not have platform administrator access.'); }
  return user;
}
