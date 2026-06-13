<script setup>
import { api, auth } from '@/api'
import { ref } from 'vue'
import { useRouter } from 'vue-router'



const router  = useRouter()
// auth via api.js

const email    = ref('')
const password = ref('')
const error    = ref('')
const loading  = ref(false)

async function handleLogin() {
  loading.value = true; error.value = ''
  try {
    const data = await api('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email: email.value, password: password.value }),
    })
    auth.set(data.user, data.token)
    router.push('/home')
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="min-vh-100 d-flex">

    <!-- LEFT — Visual panel -->
    <div class="d-none d-lg-flex flex-column col-lg-6 position-relative overflow-hidden"
         style="background:#0F0F0F">
      <div class="position-absolute rounded-circle opacity-25"
           style="width:420px;height:420px;background:#E85D04;filter:blur(90px);top:-120px;left:-80px"></div>
      <div class="position-absolute rounded-circle opacity-15"
           style="width:360px;height:360px;background:#F9A826;filter:blur(70px);bottom:-80px;right:-60px"></div>

      <!-- Brand -->
      <div class="position-relative z-1 p-5 d-flex align-items-center gap-3">
        <div class="d-flex align-items-center justify-content-center rounded-3"
             style="width:36px;height:36px;background:rgba(255,255,255,0.1);border:1px solid rgba(255,255,255,0.15)">
          <i class="bi bi-book-half text-white"></i>
        </div>
        <span class="font-heading text-white fw-bold fs-4">Folio</span>
      </div>

      <!-- Stacked books illustration -->
      <div class="position-relative z-1 flex-grow-1 d-flex flex-column align-items-center justify-content-center px-5">
        <div class="position-relative mb-5" style="width:260px;height:260px">
          <div class="position-absolute rounded-3 shadow-lg"
               style="width:160px;height:210px;bottom:0;left:20px;
                      background:linear-gradient(145deg,#E85D04,#C84B31);transform:rotate(-7deg)"></div>
          <div class="position-absolute rounded-3 shadow-lg"
               style="width:160px;height:210px;bottom:16px;left:60px;
                      background:linear-gradient(145deg,#F9A826,#E85D04);transform:rotate(3deg)"></div>
          <div class="position-absolute rounded-3 d-flex flex-column justify-content-end p-4"
               style="width:160px;height:210px;bottom:28px;left:40px;
                      background:linear-gradient(145deg,#1e1e1e,#0F0F0F);
                      border:1px solid rgba(255,255,255,0.12);transform:rotate(-1deg)">
            <p class="font-heading text-white fw-bold mb-0" style="font-size:0.95rem;line-height:1.3">
              Your Next<br>Great Read
            </p>
            <p class="mb-0 mt-1" style="color:rgba(255,255,255,0.45);font-size:0.7rem">Folio Books</p>
          </div>
        </div>

        <h2 class="font-heading text-white fw-bold text-center mb-3" style="font-size:2.2rem;line-height:1.25">
          Millions of books,<br>
          <span style="color:#F9A826">one perfect shelf.</span>
        </h2>
        <p class="text-center mb-0" style="color:rgba(255,255,255,0.45);font-size:0.9rem;max-width:300px">
          Discover, buy, and explore books curated for you — powered by AI.
        </p>
      </div>

      <!-- Testimonial -->
      <div class="position-relative z-1 p-5">
        <div class="p-4 rounded-3" style="background:rgba(255,255,255,0.05);border:1px solid rgba(255,255,255,0.08)">
          <p class="mb-2" style="color:rgba(255,255,255,0.7);font-size:0.875rem;font-style:italic">
            "Folio's AI search found me a book from a blurry photo I took in a café. Incredible."
          </p>
          <p class="mb-0" style="color:rgba(255,255,255,0.35);font-size:0.75rem">— Sarah K., avid reader</p>
        </div>
      </div>
    </div>

    <!-- RIGHT — Form -->
    <div class="flex-grow-1 d-flex align-items-center justify-content-center px-4 py-5"
         style="background:#111">
      <div style="width:100%;max-width:400px">

        <!-- Mobile brand -->
        <div class="d-flex d-lg-none align-items-center gap-2 mb-5">
          <i class="bi bi-book-half fs-4 text-orange"></i>
          <span class="font-heading" style="font-size:1.8rem;color:#fff">FOLIO</span>
        </div>

        <h1 class="font-heading mb-1" style="font-size:2.8rem;color:#fff;line-height:1">WELCOME BACK</h1>
        <p class="mb-5" style="color:rgba(255,255,255,.45);font-size:0.9rem">Sign in to your reading account</p>

        <form @submit.prevent="handleLogin">
          <div class="mb-4">
            <label style="display:block;font-size:.7rem;font-weight:700;text-transform:uppercase;
                          letter-spacing:.12em;color:rgba(255,255,255,.5);margin-bottom:8px">Email</label>
            <input v-model="email" type="email" placeholder="you@example.com" required
              style="width:100%;background:#1a1a1a;border:1px solid rgba(255,255,255,.12);
                     color:#fff;padding:.85rem 1rem;border-radius:4px;font-size:.9rem;
                     outline:none;transition:border-color .2s;font-family:'DM Sans',sans-serif"
              @focus="e=>e.target.style.borderColor='rgba(232,93,4,.55)'"
              @blur="e=>e.target.style.borderColor='rgba(255,255,255,.12)'" />
          </div>

          <div class="mb-4">
            <div class="d-flex justify-content-between align-items-center mb-2">
              <label style="font-size:.7rem;font-weight:700;text-transform:uppercase;
                            letter-spacing:.12em;color:rgba(255,255,255,.5)">Password</label>
              <a href="#" class="text-decoration-none" style="font-size:.8rem;font-weight:600;color:#E85D04">Forgot?</a>
            </div>
            <input v-model="password" type="password" placeholder="••••••••" required
              style="width:100%;background:#1a1a1a;border:1px solid rgba(255,255,255,.12);
                     color:#fff;padding:.85rem 1rem;border-radius:4px;font-size:.9rem;
                     outline:none;transition:border-color .2s;font-family:'DM Sans',sans-serif"
              @focus="e=>e.target.style.borderColor='rgba(232,93,4,.55)'"
              @blur="e=>e.target.style.borderColor='rgba(255,255,255,.12)'" />
          </div>

          <div v-if="error" class="mb-3 p-3 rounded-3 text-center"
               style="background:rgba(239,68,68,.1);border:1px solid rgba(239,68,68,.3);
                      color:#fca5a5;font-size:.875rem">
            {{ error }}
          </div>

          <button type="submit" :disabled="loading"
            class="btn btn-folio-primary w-100 py-3 fw-bold">
            {{ loading ? 'Signing in…' : 'Sign In' }}
          </button>
        </form>

        <div class="d-flex align-items-center gap-2 my-4">
          <div style="flex:1;height:1px;background:rgba(255,255,255,.08)"></div>
          <span style="font-size:.72rem;color:rgba(255,255,255,.3);text-transform:uppercase;letter-spacing:.1em">demo accounts</span>
          <div style="flex:1;height:1px;background:rgba(255,255,255,.08)"></div>
        </div>

        <div class="row g-2">
          <div class="col-6">
            <button @click="email='admin@folio.com';password='admin123'"
              class="btn w-100 fw-semibold"
              style="background:rgba(232,93,4,.1);border:1px solid rgba(232,93,4,.3);
                     color:#E85D04;font-size:.85rem;border-radius:3px">
              👑 Admin
            </button>
          </div>
          <div class="col-6">
            <button @click="email='user@folio.com';password='user123'"
              class="btn w-100 fw-semibold"
              style="background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.15);
                     color:rgba(255,255,255,.7);font-size:.85rem;border-radius:3px">
              🦋 User
            </button>
          </div>
        </div>

        <p class="text-center mt-4" style="font-size:.875rem;color:rgba(255,255,255,.4)">
          New to Folio?
          <RouterLink to="/register"
            class="text-decoration-none fw-bold ms-1"
            style="color:#E85D04">Create account →</RouterLink>
        </p>
      </div>
    </div>
  </div>
</template>
