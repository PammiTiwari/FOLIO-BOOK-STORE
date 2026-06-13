<script setup>
import { api } from '@/api'
import { ref, onMounted } from 'vue'

const orders  = ref([])
const loading = ref(true)

onMounted(async () => {
  try { orders.value = await api('/orders') }
  catch {} finally { loading.value = false }
})
</script>

<template>
  <div style="background:#080808;min-height:100vh;padding:60px 0 80px">
    <div class="container" style="max-width:760px">

      <span class="label-caps d-flex align-items-center gap-2 mb-3">
        <span style="width:24px;height:1px;background:var(--orange);display:inline-block"></span>
        Purchase History
      </span>
      <h1 class="font-heading mb-5" style="font-size:clamp(2.5rem,6vw,4.5rem);color:#fff;line-height:1">
        MY ORDERS
      </h1>

      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border" style="color:#E85D04"></div>
      </div>

      <div v-else-if="!orders.length" class="text-center py-5">
        <i class="bi bi-receipt d-block mb-4" style="font-size:3rem;color:rgba(255,255,255,.15)"></i>
        <h5 class="font-heading mb-3" style="font-size:2rem;color:rgba(255,255,255,.3)">NO ORDERS YET</h5>
        <RouterLink to="/browse" class="btn btn-folio-primary mt-2 px-5 fw-bold">
          Start Shopping
        </RouterLink>
      </div>

      <div v-else class="d-flex flex-column gap-4">
        <div v-for="order in orders" :key="order.id"
             class="rounded-3 overflow-hidden"
             style="border:1px solid rgba(255,255,255,.08)">

          <!-- Order header -->
          <div class="d-flex justify-content-between align-items-center px-4 py-3"
               style="background:#111;border-bottom:1px solid rgba(255,255,255,.08)">
            <div>
              <span style="font-weight:700;font-size:.9rem;color:#fff">
                Order #{{ order.id }}
              </span>
              <span class="ms-3" style="font-size:.8rem;color:rgba(255,255,255,.4)">
                {{ new Date(order.created_at).toLocaleDateString('en-US', { month:'short', day:'numeric', year:'numeric' }) }}
              </span>
            </div>
            <div class="d-flex align-items-center gap-3">
              <span style="padding:3px 10px;border-radius:20px;font-size:.7rem;font-weight:700;
                           background:rgba(34,197,94,.15);border:1px solid rgba(34,197,94,.3);
                           color:#22c55e;text-transform:uppercase;letter-spacing:.06em">
                {{ order.status }}
              </span>
              <span style="font-weight:700;color:#F9A826;font-size:.95rem">
                ${{ order.total.toFixed(2) }}
              </span>
            </div>
          </div>

          <!-- Order items -->
          <div v-for="(item, idx) in order.items" :key="item.id">
            <div class="d-flex align-items-center gap-3 px-4 py-3">
              <div class="rounded-2 flex-shrink-0 overflow-hidden"
                   style="width:44px;height:58px;position:relative"
                   :style="`background:linear-gradient(145deg,${item.book.gradient[0]},${item.book.gradient[1]})`">
                <img v-if="item.book.cover_url"
                     :src="item.book.cover_url"
                     style="width:100%;height:100%;object-fit:cover;display:block"
                     @error="e => e.target.style.display='none'" />
              </div>
              <div class="flex-grow-1" style="min-width:0">
                <p class="mb-0 text-truncate"
                   style="font-size:.88rem;font-weight:700;color:#fff;font-family:'DM Sans',sans-serif">
                  {{ item.book.title }}
                </p>
                <p class="mb-0"
                   style="font-size:.78rem;color:rgba(255,255,255,.45);font-family:'DM Sans',sans-serif">
                  {{ item.book.author }}
                </p>
              </div>
              <div class="text-end flex-shrink-0">
                <p class="mb-0" style="font-size:.85rem;color:rgba(255,255,255,.55)">
                  ${{ item.price_at_purchase }} × {{ item.quantity }}
                </p>
                <p class="mb-0" style="font-size:.9rem;font-weight:700;color:#F9A826">
                  ${{ (item.price_at_purchase * item.quantity).toFixed(2) }}
                </p>
              </div>
            </div>
            <div v-if="idx < order.items.length - 1"
                 style="height:1px;background:rgba(255,255,255,.05);margin:0 16px"></div>
          </div>

        </div>
      </div>
    </div>
  </div>
</template>
