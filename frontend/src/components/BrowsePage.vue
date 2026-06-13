<script setup>
import { api, auth } from '@/api'
import { ref, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import BookCover from '@/components/BookCover.vue'

const vFocus = { mounted: el => el.focus() }

const route      = useRoute()
const router     = useRouter()
const books      = ref([])
const categories = ref(['All'])
const loading    = ref(true)
const search     = ref(route.query.search || '')
const category   = ref('All')
const sort       = ref('popular')
const addedId    = ref(null)

async function fetchBooks() {
  loading.value = true
  try {
    const params = new URLSearchParams()
    if (search.value) params.set('search', search.value)
    if (category.value && category.value !== 'All') params.set('category', category.value)
    params.set('sort', sort.value)
    const data = await api(`/books?${params}`)
    books.value      = data.books
    categories.value = data.categories
  } catch {} finally { loading.value = false }
}

const errorId  = ref(null)
const errorMsg = ref('')

async function addToCart(e, book) {
  e.stopPropagation()
  if (!auth.token) return router.push('/')
  if (book.stock < 1) return
  try {
    await api('/cart', { method: 'POST', body: JSON.stringify({ book_id: book.id }) })
    window.dispatchEvent(new Event('cart-updated'))
    addedId.value = book.id
    setTimeout(() => addedId.value = null, 1500)
  } catch (err) {
    errorId.value  = book.id
    errorMsg.value = err.message
    setTimeout(() => { errorId.value = null; errorMsg.value = '' }, 2500)
  }
}

// ── Admin restock (inline on Browse page) ──
const restockId  = ref(null)
const restockVal = ref(0)

function openRestock(e, book) {
  e.stopPropagation()
  restockId.value  = book.id
  restockVal.value = 50
}

async function saveRestock(book) {
  const qty = Math.max(1, parseInt(restockVal.value) || 1)
  try {
    const res = await fetch(`/api/admin/books/${book.id}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${auth.token}` },
      body: JSON.stringify({ stock: qty }),
    })
    if (res.ok) book.stock = qty
  } catch {}
  restockId.value = null
}

function restockKey(e, book) {
  if (e.key === 'Enter')  saveRestock(book)
  if (e.key === 'Escape') restockId.value = null
}

onMounted(fetchBooks)
watch([search, category, sort], fetchBooks)
</script>

<template>
  <div style="background:#080808;min-height:100vh;padding-bottom:80px">

    <!-- Page header -->
    <div style="padding:60px 0 40px;border-bottom:1px solid rgba(232,93,4,.12)">
      <div class="container">
        <span class="label-caps d-flex align-items-center gap-2 mb-3">
          <span style="width:24px;height:1px;background:var(--orange);display:inline-block"></span>
          Catalog
        </span>
        <div class="d-flex justify-content-between align-items-end flex-wrap gap-3">
          <h1 class="font-heading mb-0" style="font-size:clamp(2.5rem,6vw,5rem);color:#fff;line-height:1">
            BROWSE BOOKS
          </h1>
          <span style="color:rgba(255,255,255,.3);font-size:0.82rem;font-weight:600;
                        text-transform:uppercase;letter-spacing:.1em">
            {{ books.length }} titles found
          </span>
        </div>
      </div>
    </div>

    <div class="container" style="padding-top:40px">

      <!-- Filters -->
      <div class="row g-3 mb-5 align-items-center">
        <!-- Search -->
        <div class="col-md-5">
          <div class="d-flex align-items-center"
               style="border:1px solid rgba(255,255,255,.1);border-radius:4px;overflow:hidden;
                      background:#111;transition:border-color .2s"
               @focusin="$event.currentTarget.style.borderColor='rgba(232,93,4,.5)'"
               @focusout="$event.currentTarget.style.borderColor='rgba(255,255,255,.1)'">
            <span style="padding:0 1rem;color:rgba(255,255,255,.35)"><i class="bi bi-search"></i></span>
            <input v-model="search" type="text" placeholder="Search titles, authors…"
              style="flex:1;background:transparent;border:none;color:#fff;padding:.7rem .5rem;
                     outline:none;font-size:.9rem" />
          </div>
        </div>

        <!-- Sort -->
        <div class="col-md-3">
          <select v-model="sort" class="form-select"
                  style="font-size:.85rem;font-weight:600;text-transform:uppercase;letter-spacing:.04em">
            <option value="popular">Most Popular</option>
            <option value="rating">Top Rated</option>
            <option value="price_asc">Price: Low → High</option>
            <option value="price_desc">Price: High → Low</option>
          </select>
        </div>

        <!-- Category pills -->
        <div class="col-md-4">
          <div class="d-flex gap-2 flex-wrap">
            <button v-for="cat in categories" :key="cat"
              @click="category = cat"
              class="btn btn-sm fw-bold"
              style="font-size:0.72rem;border-radius:2px;text-transform:uppercase;letter-spacing:.06em;
                     transition:all .18s"
              :style="category===cat
                ? 'background:var(--orange);color:#fff;border:1px solid var(--orange);box-shadow:0 0 16px rgba(232,93,4,.4)'
                : 'background:transparent;color:rgba(255,255,255,.45);border:1px solid rgba(255,255,255,.12)'">
              {{ cat }}
            </button>
          </div>
        </div>
      </div>

      <!-- Loading skeletons -->
      <div v-if="loading" class="row g-4">
        <div v-for="i in 8" :key="i" class="col-6 col-md-4 col-lg-3 col-xl-2">
          <div class="rounded-2 bg-surface" style="height:290px;animation:pulse 1.4s infinite"></div>
        </div>
      </div>

      <!-- Empty state -->
      <div v-else-if="!books.length" class="text-center py-5" style="padding:80px 0 !important">
        <i class="bi bi-search d-block mb-4" style="font-size:3rem;color:rgba(255,255,255,.15)"></i>
        <h5 class="font-heading mb-2" style="font-size:2rem;color:rgba(255,255,255,.3)">NO BOOKS FOUND</h5>
        <p style="color:rgba(255,255,255,.2);font-size:.875rem">Try adjusting your search or filters</p>
        <button @click="search='';category='All'"
          class="btn btn-folio-primary mt-4 px-5">Clear Filters</button>
      </div>

      <!-- Book grid -->
      <div v-else class="row g-4">
        <div v-for="book in books" :key="book.id" class="col-6 col-md-4 col-lg-3 col-xl-2">
          <div class="book-card rounded-2 overflow-hidden h-100 position-relative"
               style="border:1px solid rgba(255,255,255,.06)"
               @click="router.push(`/books/${book.id}`)">

            <!-- Cover + out-of-stock overlay -->
            <div class="position-relative">
              <BookCover :book="book" />
              <div v-if="book.stock === 0"
                   class="position-absolute top-0 start-0 w-100 h-100 d-flex flex-column
                          align-items-center justify-content-center gap-2"
                   style="background:rgba(0,0,0,.65);backdrop-filter:blur(2px)">
                <span style="font-size:.7rem;font-weight:700;text-transform:uppercase;letter-spacing:.1em;
                             color:#fff;background:rgba(239,68,68,.75);padding:4px 10px;border-radius:3px">
                  Sold Out
                </span>
                <!-- Admin: restock input right on the overlay -->
                <div v-if="auth.isAdmin && restockId===book.id"
                     class="d-flex align-items-center gap-1" @click.stop>
                  <input v-model="restockVal" type="number" min="1"
                    @keydown="restockKey($event, book)"
                    style="width:58px;background:#0a0a0a;border:1px solid rgba(232,93,4,.7);
                           color:#fff;font-size:.78rem;padding:3px 6px;border-radius:3px;
                           outline:none;text-align:center"
                    v-focus />
                  <button @mousedown.prevent="saveRestock(book)"
                    style="background:rgba(232,93,4,.9);border:none;border-radius:3px;
                           color:#fff;font-size:.68rem;font-weight:700;padding:3px 8px;cursor:pointer">
                    ✓
                  </button>
                  <button @mousedown.prevent="restockId=null"
                    style="background:rgba(255,255,255,.1);border:none;border-radius:3px;
                           color:rgba(255,255,255,.6);font-size:.68rem;padding:3px 6px;cursor:pointer">
                    ✕
                  </button>
                </div>
                <button v-else-if="auth.isAdmin"
                  @click.stop="openRestock($event, book)"
                  style="font-size:.68rem;font-weight:700;text-transform:uppercase;letter-spacing:.06em;
                         color:#fff;background:rgba(232,93,4,.8);border:1px solid rgba(232,93,4,1);
                         padding:4px 12px;border-radius:3px;cursor:pointer">
                  + Restock
                </button>
              </div>
            </div>

            <div class="p-3">
              <p class="mb-1 line-clamp-1"
                 style="font-size:0.84rem;font-weight:700;color:#ffffff;font-family:'DM Sans',sans-serif;line-height:1.3">
                {{ book.title }}</p>
              <p class="mb-2 line-clamp-1"
                 style="font-size:0.76rem;color:rgba(255,255,255,.65);font-family:'DM Sans',sans-serif">
                {{ book.author }}</p>
              <div class="d-flex justify-content-between align-items-center mb-1">
                <span style="color:#F9A826;font-size:.75rem">{{ '★'.repeat(Math.round(book.rating)) }}</span>
                <span style="font-size:.9rem;font-weight:700;color:#F9A826">${{ book.price }}</span>
              </div>

              <!-- Stock indicator -->
              <div class="mb-2">
                <span v-if="book.stock === 0"
                      style="font-size:.68rem;font-weight:700;color:#ef4444">
                  Out of stock
                </span>
                <span v-else-if="book.stock <= 5"
                      style="font-size:.68rem;font-weight:700;color:#f97316">
                  Only {{ book.stock }} left!
                </span>
                <span v-else
                      style="font-size:.68rem;color:rgba(255,255,255,.3)">
                  {{ book.stock }} available
                </span>
              </div>

              <!-- Error flash -->
              <div v-if="errorId===book.id" class="mb-1 px-2 py-1 rounded"
                   style="background:rgba(239,68,68,.15);border:1px solid rgba(239,68,68,.3);
                          color:#fca5a5;font-size:.68rem;text-align:center">
                {{ errorMsg }}
              </div>

              <!-- Admin out-of-stock: restock button -->
              <button v-if="auth.isAdmin && book.stock === 0"
                @click.stop="openRestock($event, book)"
                class="btn btn-sm w-100 fw-bold"
                style="font-size:0.74rem;border-radius:3px;
                       background:rgba(232,93,4,.15);border:1px solid rgba(232,93,4,.4);
                       color:#E85D04">
                <i class="bi bi-plus-circle me-1"></i>Add Stock
              </button>

              <!-- Regular user or in-stock -->
              <template v-else-if="auth.token">
                <button @click.stop="addToCart($event, book)"
                  class="btn btn-sm w-100 fw-semibold"
                  :disabled="book.stock === 0"
                  :class="addedId===book.id ? 'btn-success' : 'btn-folio-dark'"
                  style="font-size:0.74rem;border-radius:3px"
                  :style="book.stock===0 ? 'opacity:.45;cursor:not-allowed' : ''">
                  <span v-if="addedId===book.id"><i class="bi bi-check-lg me-1"></i>Added!</span>
                  <span v-else-if="book.stock===0">Unavailable</span>
                  <span v-else><i class="bi bi-bag-plus me-1"></i>Add to Cart</span>
                </button>
              </template>

              <RouterLink v-else to="/" @click.stop
                class="btn btn-sm w-100 text-decoration-none btn-folio-dark"
                style="font-size:0.74rem;border-radius:3px">Sign in to Buy</RouterLink>
            </div>
          </div>
        </div>
      </div>

    </div>
  </div>
</template>

<style scoped>
.line-clamp-1 { overflow:hidden;display:-webkit-box;-webkit-line-clamp:1;-webkit-box-orient:vertical }
</style>
