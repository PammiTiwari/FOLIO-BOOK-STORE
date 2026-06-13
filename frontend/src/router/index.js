import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/',          name: 'Login',      component: () => import('@/components/LoginPage.vue') },
  { path: '/register',  name: 'Register',   component: () => import('@/components/RegisterPage.vue') },
  { path: '/home',      name: 'Home',       component: () => import('@/components/HomePage.vue'),   meta: { requiresAuth: true } },
  { path: '/browse',    name: 'Browse',     component: () => import('@/components/BrowsePage.vue'), meta: { requiresAuth: true } },
  { path: '/books/:id', name: 'BookDetail', component: () => import('@/components/BookDetailPage.vue') },
  { path: '/cart',      name: 'Cart',       component: () => import('@/components/CartPage.vue'),    meta: { requiresAuth: true } },
  { path: '/orders',    name: 'Orders',     component: () => import('@/components/OrdersPage.vue'),  meta: { requiresAuth: true } },
  { path: '/ai-search', name: 'AISearch',   component: () => import('@/components/AISearchPage.vue'),meta: { requiresAuth: true } },
  { path: '/admin',     name: 'Admin',      component: () => import('@/components/AdminPage.vue'),   meta: { requiresAuth: true, requiresAdmin: true } },
]

const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  const user  = JSON.parse(localStorage.getItem('user') || 'null')

  // Already logged in → skip login/register, go to home
  if ((to.path === '/' || to.path === '/register') && token) return next('/home')

  if (to.meta.requiresAuth && !token)                  return next('/')
  if (to.meta.requiresAdmin && user?.role !== 'admin') return next('/home')
  next()
})

export default router
