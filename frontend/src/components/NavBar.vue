<script setup>
import { ref, watch, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { api, auth } from '@/api'

const router    = useRouter()
const cartCount = ref(0)

async function fetchCartCount() {
  if (!auth.token) { cartCount.value = 0; return }
  try {
    const items = await api('/cart')
    cartCount.value = items.reduce((s, i) => s + i.quantity, 0)
  } catch { cartCount.value = 0 }
}

// Re-fetch cart whenever user logs in / out
watch(() => auth.token, fetchCartCount)

function handleLogout() {
  auth.logout()
  cartCount.value = 0
  router.push('/')
}

onMounted(() => { fetchCartCount(); window.addEventListener('cart-updated', fetchCartCount) })
onUnmounted(() => window.removeEventListener('cart-updated', fetchCartCount))
</script>

<template>
  <nav class="navbar navbar-expand-lg navbar-folio sticky-top">
    <div class="container">

      <!-- Brand -->
      <RouterLink to="/home" class="navbar-brand d-flex align-items-center gap-2">
        <div style="width:28px;height:28px;background:rgba(232,93,4,.15);
                    border:1px solid rgba(232,93,4,.35);border-radius:4px;
                    display:flex;align-items:center;justify-content:center">
          <i class="bi bi-book-half" style="font-size:.85rem;color:#E85D04"></i>
        </div>
        FOLIO
      </RouterLink>

      <button class="navbar-toggler" type="button"
        data-bs-toggle="collapse" data-bs-target="#navMenu"
        style="border:1px solid rgba(255,255,255,.12);padding:.3rem .6rem">
        <i class="bi bi-list text-white fs-5"></i>
      </button>

      <div class="collapse navbar-collapse" id="navMenu">
        <ul class="navbar-nav me-auto gap-1 ms-4">
          <li class="nav-item">
            <RouterLink to="/home" class="nav-link" active-class="active">Home</RouterLink>
          </li>
          <li class="nav-item">
            <RouterLink to="/browse" class="nav-link" active-class="active">Browse</RouterLink>
          </li>
          <li class="nav-item" v-if="auth.token">
            <RouterLink to="/ai-search" class="nav-link" active-class="active">
              <i class="bi bi-camera me-1"></i>AI Search
            </RouterLink>
          </li>
          <li class="nav-item" v-if="auth.isAdmin">
            <RouterLink to="/admin" class="nav-link" active-class="active">
              <i class="bi bi-shield-check me-1"></i>Admin
            </RouterLink>
          </li>
        </ul>

        <ul class="navbar-nav align-items-center gap-2">

          <!-- Cart -->
          <li class="nav-item" v-if="auth.token">
            <RouterLink to="/cart" class="nav-link position-relative px-2">
              <i class="bi bi-bag" style="font-size:1.1rem;color:rgba(255,255,255,.7)"></i>
              <span v-if="cartCount > 0"
                class="position-absolute top-0 start-100 translate-middle badge rounded-pill"
                style="background:#E85D04;font-size:0.58rem;min-width:16px;line-height:16px">
                {{ cartCount }}
              </span>
            </RouterLink>
          </li>

          <template v-if="auth.token">
            <li class="nav-item">
              <RouterLink to="/orders" class="nav-link">
                <i class="bi bi-receipt me-1"></i>Orders
              </RouterLink>
            </li>
            <li class="nav-item">
              <button @click="handleLogout"
                class="btn btn-sm fw-bold"
                style="background:transparent;border:1px solid rgba(255,255,255,.15);
                       color:rgba(255,255,255,.55);border-radius:3px;font-size:.72rem;
                       text-transform:uppercase;letter-spacing:.06em;
                       transition:all .2s;padding:.35rem 1rem"
                @mouseenter="e=>{e.target.style.borderColor='rgba(232,93,4,.5)';e.target.style.color='#E85D04'}"
                @mouseleave="e=>{e.target.style.borderColor='rgba(255,255,255,.15)';e.target.style.color='rgba(255,255,255,.55)'}">
                <i class="bi bi-box-arrow-right me-1"></i>Logout
              </button>
            </li>
          </template>
          <template v-else>
            <li class="nav-item">
              <RouterLink to="/"
                class="btn btn-sm fw-bold"
                style="background:transparent;border:1px solid rgba(255,255,255,.2);
                       color:rgba(255,255,255,.7);border-radius:3px;font-size:.72rem;
                       text-transform:uppercase;letter-spacing:.06em;padding:.35rem 1.2rem">
                Sign In
              </RouterLink>
            </li>
            <li class="nav-item">
              <RouterLink to="/register" class="btn btn-sm btn-folio-primary px-3"
                style="font-size:.72rem">Register</RouterLink>
            </li>
          </template>
        </ul>
      </div>
    </div>
  </nav>
</template>
