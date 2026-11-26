export const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const API = API_BASE
export const token = { get:()=>localStorage.getItem('orbit_token'), set:(v:string)=>localStorage.setItem('orbit_token',v), clear:()=>localStorage.removeItem('orbit_token') }
export async function request(path:string, options:RequestInit={}) {
  const headers = new Headers(options.headers || {})
  if (token.get()) headers.set('Authorization', `Bearer ${token.get()}`)
  if (!(options.body instanceof FormData) && options.body) headers.set('Content-Type','application/json')
  const res = await fetch(`${API}${path}`, {...options, headers})
  if (!res.ok) { const data=await res.json().catch(()=>({})); throw new Error(data.detail || `Request failed (${res.status})`) }
  if (res.status===204) return null
  return res.json()
}
export const api = {
  login:(email:string,password:string)=>request('/api/auth/login',{method:'POST',body:JSON.stringify({email,password})}),
  register:(name:string,email:string,password:string)=>request('/api/auth/register',{method:'POST',body:JSON.stringify({name,email,password})}),
  me:()=>request('/api/me'),
  updateMe:(data:any)=>request('/api/me',{method:'PATCH',body:JSON.stringify(data)}),
  avatar:(file:File)=>{const f=new FormData();f.append('file',file);return request('/api/me/avatar',{method:'POST',body:f})},
  tasks:()=>request('/api/tasks'), addTask:(x:any)=>request('/api/tasks',{method:'POST',body:JSON.stringify(x)}),
  updateTask:(id:number,x:any)=>request(`/api/tasks/${id}`,{method:'PATCH',body:JSON.stringify(x)}), deleteTask:(id:number)=>request(`/api/tasks/${id}`,{method:'DELETE'}),
  projects:()=>request('/api/projects'), addProject:(x:any)=>request('/api/projects',{method:'POST',body:JSON.stringify(x)}),
  notes:()=>request('/api/notes'), addNote:(x:any)=>request('/api/notes',{method:'POST',body:JSON.stringify(x)}),
  updateNote:(id:number,x:any)=>request(`/api/notes/${id}`,{method:'PATCH',body:JSON.stringify(x)}), deleteNote:(id:number)=>request(`/api/notes/${id}`,{method:'DELETE'}),
  habits:()=>request('/api/habits'), addHabit:(x:any)=>request('/api/habits',{method:'POST',body:JSON.stringify(x)}),
  completeHabit:(id:number)=>request(`/api/habits/${id}/complete`,{method:'POST'}), deleteHabit:(id:number)=>request(`/api/habits/${id}`,{method:'DELETE'}),
  dashboard:()=>request('/api/dashboard'), users:()=>request('/api/admin/users'),
  userStatus:(id:number,active:boolean)=>request(`/api/admin/users/${id}/status?active=${active}`,{method:'PATCH'})
}
