<script setup>
import { api, auth } from '@/api'
import { ref, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import BookCover from '@/components/BookCover.vue'

const route   = useRoute()
const router  = useRouter()
const book    = ref(null)
const loading = ref(true)
const qty     = ref(1)
const adding  = ref(false)
const added   = ref(false)

async function loadBook() {
  loading.value = true; book.value = null
  try { book.value = await api(`/books/${route.params.id}`) }
  catch {} finally { loading.value = false }
}

async function addToCart() {
  if (!auth.token) return router.push('/')
  adding.value = true
  try {
    await api('/cart', { method: 'POST', body: JSON.stringify({ book_id: book.value.id, quantity: qty.value }) })
    window.dispatchEvent(new Event('cart-updated'))
    added.value = true
    setTimeout(() => added.value = false, 2000)
  } catch (e) { alert(e.message) }
  finally { adding.value = false }
}

onMounted(loadBook)
watch(() => route.params.id, loadBook)
</script>

<template>
  <div style="background:#080808;min-height:100vh;padding:48px 0 80px">
    <div class="container">

      <button @click="router.back()"
        class="btn btn-sm fw-bold mb-5 d-flex align-items-center gap-2"
        style="background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);
               color:rgba(255,255,255,.7);border-radius:3px;font-size:.78rem;
               text-transform:uppercase;letter-spacing:.06em">
        <i class="bi bi-arrow-left"></i> Back
      </button>

      <!-- Loading skeleton -->
      <div v-if="loading" class="row g-5">
        <div class="col-md-4">
          <div class="rounded-3" style="aspect-ratio:2/3;background:#1a1a1a;animation:pulse 1.5s infinite"></div>
        </div>
        <div class="col-md-8">
          <div class="rounded mb-3" style="height:2.5rem;width:70%;background:#1a1a1a;animation:pulse 1.5s infinite"></div>
          <div class="rounded mb-2" style="height:1rem;width:40%;background:#1a1a1a;animation:pulse 1.5s infinite"></div>
          <div class="rounded" style="height:8rem;background:#1a1a1a;animation:pulse 1.5s infinite"></div>
        </div>
      </div>

      <!-- Book detail -->
      <div v-else-if="book" class="row g-5">

        <!-- Cover -->
        <div class="col-md-4 col-lg-3">
          <div class="rounded-3 overflow-hidden" style="box-shadow:0 24px 60px rgba(0,0,0,.7)">
            <BookCover :book="book" />
          </div>
        </div>

        <!-- Info -->
        <div class="col-md-8 col-lg-9">

          <!-- Category badge -->
          <span class="d-inline-block mb-3 px-3 py-1"
                style="background:rgba(232,93,4,.15);border:1px solid rgba(232,93,4,.35);
                       color:#F9A826;font-size:.7rem;font-weight:700;letter-spacing:.1em;
                       text-transform:uppercase;border-radius:3px">
            {{ book.category }}
          </span>

          <h1 class="font-heading mb-1"
              style="font-size:clamp(2rem,5vw,3.2rem);color:#fff;line-height:1.05">
            {{ book.title }}
          </h1>
          <p class="mb-4" style="color:rgba(255,255,255,.5);font-size:1rem">
            by <span style="color:rgba(255,255,255,.8);font-weight:600">{{ book.author }}</span>
          </p>

          <!-- Rating row -->
          <div class="d-flex align-items-center gap-3 mb-5 flex-wrap">
            <div class="d-flex align-items-center gap-1">
              <span style="color:#F9A826;font-size:1.1rem">{{ '★'.repeat(Math.round(book.rating)) }}</span>
              <span style="color:#fff;font-weight:700;margin-left:4px">{{ book.rating }}</span>
            </div>
            <span style="color:rgba(255,255,255,.35);font-size:.85rem">
              {{ book.reviews?.toLocaleString() }} reviews
            </span>
            <span v-if="book.pages" style="color:rgba(255,255,255,.35);font-size:.85rem">
              {{ book.pages }} pages
            </span>
          </div>

          <!-- Description -->
          <p class="mb-5"
             style="font-size:1rem;line-height:1.8;max-width:600px;color:rgba(255,255,255,.65)">
            {{ book.description }}
          </p>

          <!-- Tags -->
          <div class="d-flex flex-wrap gap-2 mb-5">
            <span v-for="tag in book.tags" :key="tag"
              style="padding:4px 12px;border-radius:3px;font-size:.74rem;font-weight:600;
                     background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.1);
                     color:rgba(255,255,255,.55)">
              {{ tag }}
            </span>
          </div>

          <!-- Purchase box -->
          <div class="d-inline-block p-5 rounded-3"
               style="min-width:300px;background:#111;border:1px solid rgba(232,93,4,.25)">

            <p class="font-heading mb-1"
               style="font-size:2.8rem;color:#F9A826;line-height:1">
              ${{ book.price }}
            </p>

            <!-- Stock status -->
            <div class="mb-4 d-flex align-items-center gap-2">
              <template v-if="book.stock === 0">
                <i class="bi bi-x-circle-fill" style="color:#ef4444"></i>
                <span style="font-size:.82rem;color:#ef4444;font-weight:600">Out of stock</span>
              </template>
              <template v-else-if="book.stock <= 5">
                <i class="bi bi-exclamation-circle-fill" style="color:#f97316"></i>
                <span style="font-size:.82rem;color:#f97316;font-weight:600">
                  Only {{ book.stock }} left — order soon!
                </span>
              </template>
              <template v-else>
                <i class="bi bi-check-circle-fill" style="color:#22c55e"></i>
                <span style="font-size:.82rem;color:rgba(255,255,255,.55)">
                  {{ book.stock }} copies available
                </span>
              </template>
            </div>

            <!-- Qty selector (hidden when out of stock) -->
            <div v-if="book.stock > 0" class="d-flex align-items-center gap-3 mb-4">
              <span style="font-size:.82rem;color:rgba(255,255,255,.5);white-space:nowrap">Qty:</span>
              <div class="d-flex align-items-center"
                   style="border:1px solid rgba(255,255,255,.15);border-radius:4px;overflow:hidden">
                <button @click="qty = Math.max(1, qty - 1)"
                  style="width:36px;height:36px;background:rgba(255,255,255,.06);
                         border:none;color:#fff;font-size:1.1rem;cursor:pointer;
                         transition:background .15s"
                  @mouseenter="e=>e.target.style.background='rgba(232,93,4,.2)'"
                  @mouseleave="e=>e.target.style.background='rgba(255,255,255,.06)'">−</button>
                <span style="width:40px;text-align:center;color:#fff;font-weight:700;
                             font-size:.95rem;border-left:1px solid rgba(255,255,255,.1);
                             border-right:1px solid rgba(255,255,255,.1);line-height:36px">
                  {{ qty }}
                </span>
                <button @click="qty = Math.min(qty + 1, book.stock)"
                  style="width:36px;height:36px;background:rgba(255,255,255,.06);
                         border:none;color:#fff;font-size:1.1rem;cursor:pointer;
                         transition:background .15s"
                  :style="qty >= book.stock ? 'opacity:.35;cursor:not-allowed' : ''"
                  @mouseenter="e=>qty<book.stock && (e.target.style.background='rgba(232,93,4,.2)')"
                  @mouseleave="e=>e.target.style.background='rgba(255,255,255,.06)'">+</button>
              </div>
              <span v-if="qty >= book.stock"
                    style="font-size:.72rem;color:rgba(255,255,255,.35)">max</span>
            </div>

            <!-- CTA -->
            <RouterLink v-if="!auth.token" to="/"
              class="btn btn-folio-primary w-100 py-3 fw-bold text-decoration-none text-center d-block">
              <i class="bi bi-person me-2"></i>Sign in to Buy
            </RouterLink>

            <button v-else-if="book.stock === 0"
              disabled
              class="btn w-100 py-3 fw-bold"
              style="border-radius:3px;background:rgba(255,255,255,.07);
                     border:1px solid rgba(255,255,255,.1);color:rgba(255,255,255,.35);cursor:not-allowed">
              <i class="bi bi-x-circle me-2"></i>Out of Stock
            </button>

            <button v-else @click="addToCart" :disabled="adding"
              class="btn w-100 py-3 fw-bold"
              :class="added ? 'btn-success' : 'btn-folio-primary'"
              style="border-radius:3px">
              <span v-if="added"><i class="bi bi-check-lg me-2"></i>Added to Cart!</span>
              <span v-else-if="adding"><span class="spinner-border spinner-border-sm me-2"></span>Adding…</span>
              <span v-else><i class="bi bi-bag-plus me-2"></i>Add to Cart</span>
            </button>
          </div>
        </div>
      </div>

      <!-- Related books -->
      <div v-if="book?.related?.length" class="mt-5 pt-5"
           style="border-top:1px solid rgba(255,255,255,.08)">
        <span class="label-caps d-flex align-items-center gap-2 mb-2">
          <span style="width:20px;height:1px;background:var(--orange);display:inline-block"></span>
          More like this
        </span>
        <h4 class="font-heading mb-4" style="font-size:2rem;color:#fff">
          MORE IN {{ book.category.toUpperCase() }}
        </h4>
        <div class="row g-4">
          <div v-for="r in book.related" :key="r.id" class="col-6 col-md-3">
            <div class="book-card rounded-2 overflow-hidden"
                 style="border:1px solid rgba(255,255,255,.06)"
                 @click="router.push(`/books/${r.id}`)">
              <BookCover :book="r" />
              <div class="p-3 text-center">
                <p class="mb-1"
                   style="font-size:.82rem;font-weight:700;color:#fff;font-family:'DM Sans',sans-serif;
                          overflow:hidden;display:-webkit-box;-webkit-line-clamp:1;-webkit-box-orient:vertical">
                  {{ r.title }}
                </p>
                <span style="font-size:.85rem;font-weight:700;color:#F9A826">${{ r.price }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

    </div>
  </div>
</template>

<style scoped>
@keyframes pulse { 0%,100%{opacity:1} 50%{opacity:.4} }
</style>
