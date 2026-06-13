<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api, auth } from '@/api'
import BookCover from '@/components/BookCover.vue'

const router      = useRouter()
const dragging    = ref(false)
const preview     = ref(null)
const imageBase64 = ref('')
const mimeType    = ref('image/jpeg')
const loading     = ref(false)
const result      = ref(null)
const error       = ref('')
const addedId     = ref(null)

const prompt      = ref('')
const recLoading  = ref(false)
const recResult   = ref(null)

function onDrop(e) {
  dragging.value = false
  const file = e.dataTransfer?.files[0] || e.target.files?.[0]
  if (file) readFile(file)
}

function readFile(file) {
  mimeType.value = file.type || 'image/jpeg'
  const reader = new FileReader()
  reader.onload = (ev) => {
    preview.value     = ev.target.result
    imageBase64.value = ev.target.result.split(',')[1]
  }
  reader.readAsDataURL(file)
}

async function searchImage() {
  if (!imageBase64.value) return
  loading.value = true; result.value = null; error.value = ''
  try {
    result.value = await api('/ai/image-search', {
      method: 'POST',
      body: JSON.stringify({ imageBase64: imageBase64.value, mimeType: mimeType.value }),
    })
  } catch (e) { error.value = e.message }
  finally { loading.value = false }
}

async function getRecommendations() {
  if (!prompt.value.trim()) return
  recLoading.value = true; recResult.value = null
  try {
    recResult.value = await api('/ai/recommend', {
      method: 'POST', body: JSON.stringify({ prompt: prompt.value }),
    })
  } catch {} finally { recLoading.value = false }
}

async function addToCart(bookId) {
  if (!auth.token) return router.push('/')
  try {
    await api('/cart', { method: 'POST', body: JSON.stringify({ book_id: bookId }) })
    window.dispatchEvent(new Event('cart-updated'))
    addedId.value = bookId
    setTimeout(() => addedId.value = null, 1500)
  } catch (e) { alert(e.message) }
}
</script>

<template>
  <div style="background:#080808;min-height:100vh;padding:60px 0 80px">
    <div class="container">
    <div class="row justify-content-center">
      <div class="col-lg-9">

        <span class="label-caps d-flex align-items-center gap-2 mb-3">
          <span style="width:24px;height:1px;background:var(--orange);display:inline-block"></span>
          Image Recognition
        </span>
        <h1 class="font-heading mb-2" style="font-size:clamp(2.5rem,6vw,4.5rem);color:#fff;line-height:1">AI BOOK SEARCH</h1>
        <p class="mb-5" style="color:rgba(255,255,255,.5);font-size:0.95rem">
          Upload a photo of any book cover — our AI will identify it, describe it,
          and tell you if it's in our store.
        </p>

        <!-- Upload zone -->
        <div class="p-4 mb-4 rounded-3" style="background:#111;border:1px solid rgba(232,93,4,.2)">
          <h5 class="fw-bold mb-3" style="color:#fff;font-family:'DM Sans',sans-serif">
            <i class="bi bi-camera me-2 text-orange"></i>Search by Image</h5>

          <label class="upload-zone d-flex flex-column align-items-center justify-content-center p-5 w-100 rounded-3"
                 :class="{ dragover: dragging }"
                 @dragover.prevent="dragging=true"
                 @dragleave="dragging=false"
                 @drop.prevent="onDrop"
                 style="min-height:180px;cursor:pointer">
            <input type="file" accept="image/*" class="d-none" @change="onDrop" />
            <div v-if="!preview" class="text-center">
              <i class="bi bi-cloud-upload fs-1 text-muted d-block mb-2"></i>
              <p class="fw-semibold mb-1">Drop a book cover here or click to browse</p>
              <p class="text-muted mb-0" style="font-size:0.85rem">JPG · PNG · WEBP</p>
            </div>
            <div v-else class="position-relative d-inline-block">
              <img :src="preview" class="rounded-3 shadow-sm"
                   style="max-height:240px;max-width:100%;object-fit:contain" />
              <button @click.prevent="preview=null;imageBase64='';result=null"
                class="btn btn-sm btn-dark position-absolute top-0 end-0 rounded-circle"
                style="width:26px;height:26px;padding:0;font-size:0.7rem;line-height:1">✕</button>
            </div>
          </label>

          <button @click="searchImage" :disabled="!imageBase64 || loading"
            class="btn btn-folio-primary w-100 py-3 mt-3 fw-bold rounded-3">
            <span v-if="loading">
              <span class="spinner-border spinner-border-sm me-2"></span>Analysing image…
            </span>
            <span v-else><i class="bi bi-search me-2"></i>Identify This Book</span>
          </button>
          <div v-if="error" class="alert alert-danger mt-3 rounded-3 py-2 text-center" style="font-size:0.875rem">
            {{ error }}
          </div>
        </div>

        <!-- AI Result -->
        <div v-if="result" class="mb-5">

          <!-- In-store status banner -->
          <div v-if="result.exactMatch"
               class="d-flex align-items-center gap-3 p-4 rounded-4 mb-4"
               style="background:#d1fae5;border:1.5px solid #6ee7b7">
            <i class="bi bi-check-circle-fill fs-3 text-success"></i>
            <div>
              <p class="fw-bold mb-0" style="color:#065f46">Great news — this book is in our store!</p>
              <p class="mb-0" style="color:#047857;font-size:0.875rem">Add it to your cart below.</p>
            </div>
          </div>

          <div v-else-if="result.analysis?.isBookCover"
               class="d-flex align-items-center gap-3 p-4 rounded-4 mb-4"
               style="background:#fef3c7;border:1.5px solid #fcd34d">
            <i class="bi bi-exclamation-circle-fill fs-3" style="color:#d97706"></i>
            <div>
              <p class="fw-bold mb-0" style="color:#92400e">This book isn't in our catalog yet</p>
              <p class="mb-0" style="color:#b45309;font-size:0.875rem">Here are similar books you might enjoy.</p>
            </div>
          </div>

          <!-- AI description card -->
          <div v-if="result.analysis?.isBookCover && result.analysis?.detectedBook"
               class="p-4 rounded-4 mb-4"
               style="background:#0F0F0F;border:1px solid #2a2a2a">
            <div class="d-flex gap-4 align-items-start">
              <div class="rounded-circle flex-shrink-0 d-flex align-items-center justify-content-center"
                   style="width:44px;height:44px;background:rgba(249,168,38,0.15);border:1px solid rgba(249,168,38,0.3)">
                <i class="bi bi-robot text-warning fs-5"></i>
              </div>
              <div class="flex-grow-1">
                <div class="d-flex align-items-center gap-2 flex-wrap mb-2">
                  <span class="fw-bold text-white" style="font-size:1rem">
                    {{ result.analysis.detectedBook.title }}
                  </span>
                  <span v-if="result.analysis.detectedBook.author" class="text-muted" style="font-size:0.875rem">
                    — {{ result.analysis.detectedBook.author }}
                  </span>
                  <span v-if="result.analysis.detectedBook.genre"
                        class="badge rounded-pill" style="background:rgba(232,93,4,0.2);color:#E85D04;font-size:0.72rem">
                    {{ result.analysis.detectedBook.genre }}
                  </span>
                  <span v-if="result.analysis.detectedBook.year"
                        class="text-muted" style="font-size:0.75rem">
                    ({{ result.analysis.detectedBook.year }})
                  </span>
                </div>
                <p v-if="result.analysis.detectedBook.description"
                   class="mb-2" style="color:rgba(255,255,255,0.75);font-size:0.9rem;line-height:1.65">
                  {{ result.analysis.detectedBook.description }}
                </p>
                <p class="mb-0" style="color:rgba(255,255,255,0.4);font-size:0.82rem;font-style:italic">
                  {{ result.analysis.aiMessage }}
                </p>
              </div>
            </div>
          </div>

          <!-- Non-book image -->
          <div v-else-if="!result.analysis?.isBookCover"
               class="p-4 rounded-4 mb-4" style="background:#0F0F0F;border:1px solid #2a2a2a">
            <div class="d-flex gap-3 align-items-start">
              <i class="bi bi-robot text-warning fs-4 flex-shrink-0"></i>
              <p class="mb-0" style="color:rgba(255,255,255,0.7);font-size:0.9rem;line-height:1.6">
                {{ result.analysis?.aiMessage || "That doesn't look like a book cover, but here are some books based on what I see." }}
              </p>
            </div>
          </div>

          <!-- Books grid -->
          <h6 class="fw-bold mb-3"
              style="font-size:0.75rem;text-transform:uppercase;letter-spacing:.08em;color:#6B6560">
            {{ result.exactMatch ? 'Available in Our Store' : 'You Might Also Like' }}
          </h6>
          <div class="row g-3">
            <div v-for="book in result.books" :key="book.id" class="col-6 col-md-4 col-lg-3">
              <div class="book-card rounded-2 overflow-hidden h-100"
                   style="border:1px solid rgba(255,255,255,.06)"
                   @click="router.push(`/books/${book.id}`)">
                <BookCover :book="book" />
                <div class="p-3">
                  <p class="mb-1 line-clamp-1"
                     style="font-size:0.84rem;font-weight:700;color:#fff;font-family:'DM Sans',sans-serif">{{ book.title }}</p>
                  <p class="mb-2 line-clamp-1"
                     style="font-size:0.75rem;color:rgba(255,255,255,.65);font-family:'DM Sans',sans-serif">{{ book.author }}</p>
                  <div class="d-flex justify-content-between align-items-center mb-2">
                    <span style="color:#F9A826;font-size:.72rem">{{ '★'.repeat(Math.round(book.rating)) }}</span>
                    <span style="font-size:.88rem;font-weight:700;color:#F9A826">${{ book.price }}</span>
                  </div>
                  <button v-if="auth.token" @click.stop="addToCart(book.id)"
                    class="btn btn-sm w-100 rounded-2 fw-semibold"
                    :class="addedId===book.id ? 'btn-success' : 'btn-folio-dark'"
                    style="font-size:0.75rem">
                    <span v-if="addedId===book.id"><i class="bi bi-check-lg me-1"></i>Added!</span>
                    <span v-else><i class="bi bi-bag-plus me-1"></i>Add to Cart</span>
                  </button>
                  <RouterLink v-else to="/" @click.stop
                    class="btn btn-outline-secondary btn-sm w-100 rounded-2 text-decoration-none"
                    style="font-size:0.75rem">Sign in to Buy</RouterLink>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- AI Recommendations -->
        <div class="p-4 rounded-3 mt-4" style="background:#111;border:1px solid rgba(232,93,4,.2)">
          <h5 class="fw-bold mb-1" style="color:#fff;font-family:'DM Sans',sans-serif">
            <i class="bi bi-stars me-2 text-orange"></i>Ask for Recommendations</h5>
          <p class="mb-3" style="color:rgba(255,255,255,.5);font-size:0.875rem">
            Describe what you want — mood, genre, a book you loved — and our AI picks from our catalog.
          </p>
          <div class="d-flex mb-3" style="border:1px solid rgba(232,93,4,.3);border-radius:4px;overflow:hidden">
            <input v-model="prompt" @keydown.enter="getRecommendations" type="text"
              placeholder="e.g. a gripping thriller like Gone Girl, or sci-fi for beginners"
              style="flex:1;background:#141414;border:none;color:#fff;padding:.75rem 1rem;
                     outline:none;font-size:0.9rem;font-family:'DM Sans',sans-serif" />
            <button @click="getRecommendations" :disabled="!prompt.trim() || recLoading"
              class="btn btn-folio-primary fw-semibold px-4" style="border-radius:0">
              <span v-if="recLoading"><span class="spinner-border spinner-border-sm"></span></span>
              <span v-else><i class="bi bi-send"></i></span>
            </button>
          </div>
          <div v-if="recResult">
            <div class="p-3 rounded-3 mb-4"
                 style="background:rgba(232,93,4,.08);border:1px solid rgba(232,93,4,.2);
                        font-size:0.875rem;color:rgba(255,255,255,.8)">
              <i class="bi bi-chat-quote me-2 text-orange"></i>{{ recResult.message }}
            </div>
            <div class="row g-3">
              <div v-for="book in recResult.books" :key="book.id" class="col-6 col-md-3">
                <div class="book-card rounded-2 overflow-hidden"
                     style="border:1px solid rgba(255,255,255,.06)"
                     @click="router.push(`/books/${book.id}`)">
                  <BookCover :book="book" />
                  <div class="p-2 text-center">
                    <p class="mb-0 line-clamp-1"
                       style="font-size:0.8rem;font-weight:700;color:#fff;font-family:'DM Sans',sans-serif">{{ book.title }}</p>
                    <span style="font-size:0.82rem;font-weight:700;color:#F9A826">${{ book.price }}</span>
                  </div>
                </div>
              </div>
            </div>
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
