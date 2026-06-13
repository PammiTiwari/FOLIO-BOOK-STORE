<script setup>
import { api } from '@/api'
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router  = useRouter()
const items   = ref([])
const loading = ref(true)
const placing = ref(false)
const ordered = ref(false)

const total = computed(() =>
  items.value.reduce((s, i) => s + i.book.price * i.quantity, 0).toFixed(2)
)

const hasStockIssue = computed(() =>
  items.value.some(i => i.quantity > i.book.stock)
)

async function loadCart() {
  loading.value = true
  try { items.value = await api('/cart') }
  catch {} finally { loading.value = false }
}

async function updateQty(item, qty) {
  try {
    await api(`/cart/${item.id}`, { method: 'PUT', body: JSON.stringify({ quantity: qty }) })
    await loadCart()
    window.dispatchEvent(new Event('cart-updated'))
  } catch {}
}

async function removeItem(item) {
  try {
    await api(`/cart/${item.id}`, { method: 'DELETE' })
    await loadCart()
    window.dispatchEvent(new Event('cart-updated'))
  } catch {}
}

async function checkout() {
  placing.value = true
  try {
    await api('/orders', { method: 'POST' })
    ordered.value = true
    items.value   = []
    window.dispatchEvent(new Event('cart-updated'))
  } catch {} finally { placing.value = false }
}

onMounted(loadCart)
</script>

<template>
  <div style="background:#080808;min-height:100vh;padding:60px 0 80px">
    <div class="container" style="max-width:860px">

      <span class="label-caps d-flex align-items-center gap-2 mb-3">
        <span style="width:24px;height:1px;background:var(--orange);display:inline-block"></span>
        Shopping
      </span>
      <h1 class="font-heading mb-5" style="font-size:clamp(2.5rem,6vw,4.5rem);color:#fff;line-height:1">
        YOUR CART
      </h1>

      <!-- Success -->
      <div v-if="ordered" class="text-center py-5">
        <div class="d-inline-flex align-items-center justify-content-center rounded-circle mb-4"
             style="width:80px;height:80px;background:rgba(34,197,94,.15);border:1px solid rgba(34,197,94,.3)">
          <i class="bi bi-check-lg" style="font-size:2rem;color:#22c55e"></i>
        </div>
        <h3 class="font-heading mb-2" style="font-size:2.5rem;color:#fff">ORDER PLACED!</h3>
        <p class="mb-5" style="color:rgba(255,255,255,.5)">A confirmation email is on its way.</p>
        <button @click="router.push('/orders')" class="btn btn-folio-primary px-5 py-2 fw-bold me-3">
          View Orders
        </button>
        <button @click="router.push('/browse')"
          class="btn fw-bold px-5 py-2"
          style="background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.15);
                 color:rgba(255,255,255,.7);border-radius:3px">
          Browse More
        </button>
      </div>

      <!-- Loading -->
      <div v-else-if="loading" class="text-center py-5">
        <div class="spinner-border" style="color:#E85D04"></div>
      </div>

      <!-- Empty -->
      <div v-else-if="!items.length" class="text-center py-5">
        <i class="bi bi-bag d-block mb-4" style="font-size:3rem;color:rgba(255,255,255,.15)"></i>
        <h5 class="font-heading mb-3" style="font-size:2rem;color:rgba(255,255,255,.3)">CART IS EMPTY</h5>
        <button @click="router.push('/browse')" class="btn btn-folio-primary px-5 py-2 fw-bold mt-2">
          Start Shopping
        </button>
      </div>

      <!-- Cart items -->
      <div v-else>

        <!-- Item list -->
        <div class="rounded-3 overflow-hidden mb-4"
             style="border:1px solid rgba(255,255,255,.08)">
          <div v-for="(item, idx) in items" :key="item.id">
            <div class="d-flex align-items-center gap-4 p-4">

              <!-- Mini cover -->
              <div class="rounded-2 flex-shrink-0 overflow-hidden"
                   style="width:54px;height:72px;position:relative"
                   :style="`background:linear-gradient(145deg,${item.book.gradient[0]},${item.book.gradient[1]})`">
                <img v-if="item.book.cover_url"
                     :src="item.book.cover_url"
                     style="width:100%;height:100%;object-fit:cover;display:block"
                     @error="e => e.target.style.display='none'" />
              </div>

              <!-- Title / author / price -->
              <div class="flex-grow-1" style="min-width:0">
                <p class="mb-0 text-truncate"
                   style="font-size:.95rem;font-weight:700;color:#fff;font-family:'DM Sans',sans-serif">
                  {{ item.book.title }}
                </p>
                <p class="mb-2"
                   style="font-size:.82rem;color:rgba(255,255,255,.5);font-family:'DM Sans',sans-serif">
                  {{ item.book.author }}
                </p>
                <span style="font-size:.9rem;font-weight:700;color:#F9A826">${{ item.book.price }}</span>
              </div>

              <!-- Qty controls -->
              <div class="d-flex align-items-center flex-shrink-0"
                   style="border:1px solid rgba(255,255,255,.12);border-radius:4px;overflow:hidden">
                <button @click="updateQty(item, item.quantity - 1)"
                  style="width:34px;height:34px;background:rgba(255,255,255,.05);
                         border:none;color:#fff;font-size:1rem;cursor:pointer">−</button>
                <span style="width:36px;text-align:center;color:#fff;font-weight:700;font-size:.9rem;
                             border-left:1px solid rgba(255,255,255,.1);
                             border-right:1px solid rgba(255,255,255,.1);line-height:34px">
                  {{ item.quantity }}
                </span>
                <button @click="updateQty(item, item.quantity + 1)"
                  style="width:34px;height:34px;background:rgba(255,255,255,.05);
                         border:none;color:#fff;font-size:1rem;cursor:pointer">+</button>
              </div>

              <!-- Line total -->
              <p class="mb-0 flex-shrink-0 text-end"
                 style="width:72px;font-weight:700;color:#fff;font-size:.95rem">
                ${{ (item.book.price * item.quantity).toFixed(2) }}
              </p>

              <!-- Remove -->
              <button @click="removeItem(item)"
                style="background:none;border:none;color:rgba(255,255,255,.3);
                       cursor:pointer;font-size:1rem;padding:4px;transition:color .15s"
                @mouseenter="e=>e.target.style.color='#ef4444'"
                @mouseleave="e=>e.target.style.color='rgba(255,255,255,.3)'">
                <i class="bi bi-x-lg"></i>
              </button>
            </div>

            <div v-if="idx < items.length - 1"
                 style="height:1px;background:rgba(255,255,255,.06);margin:0 16px"></div>
          </div>
        </div>

        <!-- Order summary -->
        <div class="p-4 rounded-3 ms-auto" style="max-width:320px;background:#111;border:1px solid rgba(232,93,4,.2)">
          <h5 class="fw-bold mb-4"
              style="font-family:'DM Sans',sans-serif;color:#fff;font-size:1rem;
                     text-transform:uppercase;letter-spacing:.06em">
            Order Summary
          </h5>
          <div class="d-flex justify-content-between mb-2" style="font-size:.9rem">
            <span style="color:rgba(255,255,255,.5)">Subtotal ({{ items.length }} items)</span>
            <span style="color:#fff;font-weight:600">${{ total }}</span>
          </div>
          <div class="d-flex justify-content-between mb-3" style="font-size:.9rem">
            <span style="color:rgba(255,255,255,.5)">Delivery</span>
            <span style="color:#22c55e;font-weight:600">Free</span>
          </div>
          <div style="height:1px;background:rgba(255,255,255,.08);margin:12px 0 16px"></div>
          <div class="d-flex justify-content-between mb-4">
            <span style="font-weight:700;color:#fff;font-size:1.05rem">Total</span>
            <span style="font-weight:700;color:#F9A826;font-size:1.2rem">${{ total }}</span>
          </div>
          <!-- Stock warning -->
          <div v-if="hasStockIssue" class="mb-3 p-3 rounded-3"
               style="background:rgba(239,68,68,.1);border:1px solid rgba(239,68,68,.3);
                      color:#fca5a5;font-size:.8rem">
            <i class="bi bi-exclamation-circle me-1"></i>
            Some items exceed available stock. Update quantities to proceed.
          </div>

          <button @click="checkout" :disabled="placing || hasStockIssue"
            class="btn btn-folio-primary w-100 py-3 fw-bold"
            :style="hasStockIssue ? 'opacity:.45;cursor:not-allowed' : ''">
            {{ placing ? 'Placing Order…' : 'Place Order' }}
          </button>
        </div>

      </div>
    </div>
  </div>
</template>
