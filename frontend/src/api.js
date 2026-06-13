import { reactive } from 'vue'

// Single reactive object — components read auth.state.token/user directly
// so Vue's template reactivity picks up changes automatically
export const auth = reactive({
  user:  JSON.parse(localStorage.getItem('user')  || 'null'),
  token: localStorage.getItem('token') || null,

  get isLoggedIn() { return !!this.token },
  get isAdmin()    { return this.user?.role === 'admin' },

  set(user, token) {
    this.user  = user
    this.token = token
    localStorage.setItem('user',  JSON.stringify(user))
    localStorage.setItem('token', token)
  },
  logout() {
    this.user  = null
    this.token = null
    localStorage.removeItem('user')
    localStorage.removeItem('token')
  },
})

export async function api(path, options = {}) {
  const res = await fetch(`/api${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(auth.token ? { Authorization: `Bearer ${auth.token}` } : {}),
      ...(options.headers || {}),
    },
  })
  const data = await res.json().catch(() => ({}))
  if (res.status === 401 && path !== '/auth/login' && path !== '/auth/register') {
    auth.logout()
  }
  if (!res.ok) throw new Error(data.error || data.message || 'Request failed')
  return data
}
