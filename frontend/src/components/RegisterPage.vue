<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api, auth } from '@/api'

const router   = useRouter()
const name     = ref('')
const email    = ref('')
const password = ref('')
const confirm  = ref('')
const error    = ref('')
const loading  = ref(false)

function validate() {
  if (!name.value.trim() || name.value.trim().length < 2)
    return 'Name must be at least 2 characters'
  if (!email.value.includes('@'))
    return 'Enter a valid email address'
  if (password.value.length < 6)
    return 'Password must be at least 6 characters'
  if (password.value !== confirm.value)
    return 'Passwords do not match'
  return null
}

async function handleRegister() {
  error.value = validate()
  if (error.value) return
  loading.value = true
  try {
    const data = await api('/auth/register', {
      method: 'POST',
      body: JSON.stringify({ name: name.value.trim(), email: email.value.trim(), password: password.value }),
    })
    auth.set(data.user, data.token)
    router.push('/home')
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

const inputStyle = `width:100%;background:#1a1a1a;border:1px solid rgba(255,255,255,.12);
  color:#fff;padding:.85rem 1rem;border-radius:4px;font-size:.9rem;
  outline:none;font-family:'DM Sans',sans-serif;transition:border-color .2s`
</script>

<template>
  <div class="min-vh-100 d-flex" style="background:#080808">

    <!-- LEFT decorative panel -->
    <div class="d-none d-lg-flex flex-column col-lg-5 position-relative overflow-hidden"
         style="background:#0a0a0a;border-right:1px solid rgba(232,93,4,.15)">
      <div class="position-absolute" style="width:500px;height:500px;top:-100px;left:-100px;
           background:radial-gradient(circle,rgba(232,93,4,.1) 0%,transparent 65%);pointer-events:none"></div>

      <div class="position-relative p-5 d-flex align-items-center gap-3" style="z-index:1">
        <div style="width:30px;height:30px;background:rgba(232,93,4,.15);border:1px solid rgba(232,93,4,.3);
                    border-radius:4px;display:flex;align-items:center;justify-content:center">
          <i class="bi bi-book-half" style="color:#E85D04;font-size:.8rem"></i>
        </div>
        <span class="font-heading" style="font-size:1.8rem;color:#fff;letter-spacing:.1em">FOLIO</span>
      </div>

      <div class="position-relative flex-grow-1 d-flex flex-column justify-content-center px-5" style="z-index:1">
        <h2 class="font-heading mb-4" style="font-size:3.5rem;color:#fff;line-height:1">
          JOIN THE<br>
          <span style="color:#E85D04;text-shadow:0 0 30px rgba(232,93,4,.4)">LIBRARY.</span>
        </h2>
        <p style="color:rgba(255,255,255,.4);font-size:.95rem;line-height:1.7;max-width:280px">
          Create your account and start exploring thousands of books curated for you.
        </p>

        <div class="mt-5 d-flex flex-column gap-3">
          <div v-for="f in ['AI Image Book Search','Personalised Recommendations','Order History & Tracking']"
               :key="f" class="d-flex align-items-center gap-3">
            <div style="width:20px;height:20px;border-radius:50%;
                        background:rgba(34,197,94,.15);border:1px solid rgba(34,197,94,.3);
                        display:flex;align-items:center;justify-content:center;flex-shrink:0">
              <i class="bi bi-check" style="color:#22c55e;font-size:.65rem"></i>
            </div>
            <span style="font-size:.85rem;color:rgba(255,255,255,.55)">{{ f }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- RIGHT — Form -->
    <div class="flex-grow-1 d-flex align-items-center justify-content-center px-4 py-5"
         style="background:#111">
      <div style="width:100%;max-width:420px">

        <!-- Mobile brand -->
        <div class="d-flex d-lg-none align-items-center gap-2 mb-5">
          <i class="bi bi-book-half text-orange"></i>
          <span class="font-heading" style="font-size:1.8rem;color:#fff">FOLIO</span>
        </div>

        <h1 class="font-heading mb-1" style="font-size:2.8rem;color:#fff;line-height:1">CREATE ACCOUNT</h1>
        <p class="mb-5" style="color:rgba(255,255,255,.45);font-size:.9rem">Start your reading journey today</p>

        <form @submit.prevent="handleRegister" novalidate>

          <!-- Name -->
          <div class="mb-4">
            <label style="display:block;font-size:.7rem;font-weight:700;text-transform:uppercase;
                          letter-spacing:.12em;color:rgba(255,255,255,.5);margin-bottom:8px">Full Name</label>
            <input v-model="name" type="text" placeholder="Your name" autocomplete="name"
              :style="[inputStyle, error && name.trim().length < 2 ? ';border-color:rgba(239,68,68,.6)' : '']"
              @focus="e=>e.target.style.borderColor='rgba(232,93,4,.55)'"
              @blur="e=>e.target.style.borderColor=(error && name.trim().length<2 ? 'rgba(239,68,68,.6)' : 'rgba(255,255,255,.12)')" />
          </div>

          <!-- Email -->
          <div class="mb-4">
            <label style="display:block;font-size:.7rem;font-weight:700;text-transform:uppercase;
                          letter-spacing:.12em;color:rgba(255,255,255,.5);margin-bottom:8px">Email</label>
            <input v-model="email" type="email" placeholder="you@example.com" autocomplete="email"
              :style="[inputStyle, error && !email.includes('@') ? ';border-color:rgba(239,68,68,.6)' : '']"
              @focus="e=>e.target.style.borderColor='rgba(232,93,4,.55)'"
              @blur="e=>e.target.style.borderColor=(error && !email.includes('@') ? 'rgba(239,68,68,.6)' : 'rgba(255,255,255,.12)')" />
          </div>

          <!-- Password -->
          <div class="mb-2">
            <label style="display:block;font-size:.7rem;font-weight:700;text-transform:uppercase;
                          letter-spacing:.12em;color:rgba(255,255,255,.5);margin-bottom:8px">Password</label>
            <input v-model="password" type="password" placeholder="Min 6 characters" autocomplete="new-password"
              :style="[inputStyle, error && password.length < 6 ? ';border-color:rgba(239,68,68,.6)' : '']"
              @focus="e=>e.target.style.borderColor='rgba(232,93,4,.55)'"
              @blur="e=>e.target.style.borderColor=(error && password.length<6 ? 'rgba(239,68,68,.6)' : 'rgba(255,255,255,.12)')" />
            <!-- Strength bar -->
            <div v-if="password.length" class="d-flex gap-1 mt-2">
              <div v-for="i in 4" :key="i" class="flex-grow-1"
                   style="height:3px;border-radius:2px;transition:background .2s"
                   :style="password.length >= i*2 ? 'background:#E85D04' : 'background:rgba(255,255,255,.1)'"></div>
            </div>
          </div>

          <!-- Confirm -->
          <div class="mb-4 mt-3">
            <label style="display:block;font-size:.7rem;font-weight:700;text-transform:uppercase;
                          letter-spacing:.12em;color:rgba(255,255,255,.5);margin-bottom:8px">Confirm Password</label>
            <input v-model="confirm" type="password" placeholder="Repeat your password" autocomplete="new-password"
              :style="[inputStyle,
                       confirm && confirm !== password ? ';border-color:rgba(239,68,68,.6)' : '',
                       confirm && confirm === password ? ';border-color:rgba(34,197,94,.5)' : '']"
              @focus="e=>e.target.style.borderColor='rgba(232,93,4,.55)'"
              @blur="e=>e.target.style.borderColor=(confirm && confirm===password ? 'rgba(34,197,94,.5)' : confirm && confirm!==password ? 'rgba(239,68,68,.6)' : 'rgba(255,255,255,.12)')" />
            <div v-if="confirm && confirm === password" class="mt-1 d-flex align-items-center gap-1"
                 style="font-size:.76rem;color:#22c55e">
              <i class="bi bi-check-circle-fill"></i> Passwords match
            </div>
          </div>

          <!-- Error -->
          <div v-if="error" class="mb-3 p-3 rounded-3"
               style="background:rgba(239,68,68,.1);border:1px solid rgba(239,68,68,.3);
                      color:#fca5a5;font-size:.875rem">
            <i class="bi bi-exclamation-circle me-1"></i>{{ error }}
          </div>

          <button type="submit" :disabled="loading"
            class="btn btn-folio-primary w-100 py-3 fw-bold">
            {{ loading ? 'Creating account…' : 'Create Account' }}
          </button>
        </form>

        <p class="text-center mt-4" style="font-size:.875rem;color:rgba(255,255,255,.4)">
          Already have an account?
          <RouterLink to="/" class="text-decoration-none fw-bold ms-1" style="color:#E85D04">
            Sign in →
          </RouterLink>
        </p>
      </div>
    </div>
  </div>
</template>
