<script setup>
import { ref, onMounted } from 'vue'
import { auth } from '@/api'
import BookCover from '@/components/BookCover.vue'

// Auto-focus directive for stock input
const vFocus = { mounted: el => el.focus() }

const tab     = ref('books')
const books   = ref([])
const users   = ref([])
const orders  = ref([])
const loading = ref(true)

// ── Add Book form ──
const showModal   = ref(false)
const saving      = ref(false)
const formError   = ref('')
const imagePreview = ref(null)

const form = ref({
  title: '', author: '', price: '', category: 'Fiction',
  description: '', isbn: '', badge: '', pages: '',
  tags: '', stock: '100',
})
const imageFile = ref(null)

const CATEGORIES = ['Fiction','Mystery','Self-Help','Non-Fiction','Biography','Science','Technology','General']

// ── Stock editing ──
const editingStockId = ref(null)
const editingStockVal = ref(0)

function startEditStock(book, e) {
  e.stopPropagation()
  editingStockId.value = book.id
  editingStockVal.value = book.stock
}

async function saveStock(book) {
  const newStock = Math.max(0, parseInt(editingStockVal.value) || 0)
  try {
    const res = await fetch(`/api/admin/books/${book.id}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${auth.token}` },
      body: JSON.stringify({ stock: newStock }),
    })
    if (res.ok) {
      book.stock = newStock
    }
  } catch {}
  editingStockId.value = null
}

function stockInputKey(e, book) {
  if (e.key === 'Enter') saveStock(book)
  if (e.key === 'Escape') editingStockId.value = null
}

function openModal() {
  form.value = { title:'', author:'', price:'', category:'Fiction', description:'', isbn:'', badge:'', pages:'', tags:'', stock:'100' }
  imageFile.value = null
  imagePreview.value = null
  formError.value = ''
  showModal.value = true
}

function onImagePick(e) {
  const file = e.target.files[0]
  if (!file) return
  imageFile.value = file
  const reader = new FileReader()
  reader.onload = ev => imagePreview.value = ev.target.result
  reader.readAsDataURL(file)
}

async function submitBook() {
  if (!form.value.title.trim() || !form.value.author.trim() || !form.value.price) {
    formError.value = 'Title, author and price are required'
    return
  }
  saving.value = true
  formError.value = ''

  const fd = new FormData()
  Object.entries(form.value).forEach(([k, v]) => fd.append(k, v))
  if (imageFile.value) fd.append('image', imageFile.value)

  try {
    const res = await fetch('/api/admin/books', {
      method: 'POST',
      headers: { Authorization: `Bearer ${auth.token}` },
      body: fd,
    })
    const data = await res.json()
    if (!res.ok) throw new Error(data.error || 'Failed to add book')
    books.value.unshift(data)
    showModal.value = false
  } catch (e) {
    formError.value = e.message
  } finally {
    saving.value = false
  }
}

async function deleteBook(id) {
  if (!confirm('Delete this book?')) return
  const res = await fetch(`/api/admin/books/${id}`, {
    method: 'DELETE', headers: { Authorization: `Bearer ${auth.token}` },
  })
  if (res.ok) books.value = books.value.filter(b => b.id !== id)
}

async function load() {
  loading.value = true
  try {
    const [b, u, o] = await Promise.all([
      fetch('/api/admin/books',  { headers: { Authorization: `Bearer ${auth.token}` } }).then(r => r.json()),
      fetch('/api/admin/users',  { headers: { Authorization: `Bearer ${auth.token}` } }).then(r => r.json()),
      fetch('/api/admin/orders', { headers: { Authorization: `Bearer ${auth.token}` } }).then(r => r.json()),
    ])
    books.value  = b
    users.value  = u
    orders.value = o
  } catch {} finally { loading.value = false }
}

onMounted(load)
</script>

<template>
  <div style="background:#080808;min-height:100vh;padding:60px 0 80px">
    <div class="container">

      <!-- Header -->
      <span class="label-caps d-flex align-items-center gap-2 mb-3">
        <span style="width:24px;height:1px;background:var(--orange);display:inline-block"></span>
        Control Panel
      </span>
      <div class="d-flex justify-content-between align-items-end mb-5">
        <h1 class="font-heading mb-0" style="font-size:clamp(2.5rem,6vw,4.5rem);color:#fff;line-height:1">
          ADMIN
        </h1>
        <p style="color:rgba(255,255,255,.35);font-size:.85rem;margin-bottom:.25rem">
          Welcome, {{ auth.user?.name }}
        </p>
      </div>

      <!-- Stats -->
      <div class="row g-4 mb-5">
        <div v-for="s in [
          { icon:'bi-book',       label:'Books',       value:books.length,                                       color:'#E85D04' },
          { icon:'bi-box-seam',   label:'Total Stock', value:books.reduce((n,b)=>n+b.stock,0),                  color:'#22c55e' },
          { icon:'bi-people',     label:'Users',       value:users.length,                                       color:'#4361EE' },
          { icon:'bi-receipt',    label:'Orders',      value:orders.length,                                      color:'#2EC4B6' },
          { icon:'bi-exclamation-triangle', label:'Out of Stock', value:books.filter(b=>b.stock===0).length,    color:'#ef4444' },
        ]" :key="s.label" class="col-6 col-md-4 col-lg">
          <div class="d-flex align-items-center gap-4 rounded-3 p-4"
               style="background:#111;border:1px solid rgba(255,255,255,.07)">
            <div class="d-flex align-items-center justify-content-center rounded-3 flex-shrink-0"
                 :style="`width:52px;height:52px;background:${s.color}20;border:1px solid ${s.color}40`">
              <i :class="['bi fs-4', s.icon]" :style="`color:${s.color}`"></i>
            </div>
            <div>
              <p class="font-heading fw-bold mb-0" style="font-size:2.2rem;color:#fff">{{ s.value }}</p>
              <p class="mb-0" style="font-size:.72rem;text-transform:uppercase;letter-spacing:.08em;
                                     font-weight:700;color:rgba(255,255,255,.4)">{{ s.label }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Tabs -->
      <div class="d-flex gap-2 mb-5" style="border-bottom:1px solid rgba(255,255,255,.07);padding-bottom:0">
        <button v-for="t in ['books','users','orders']" :key="t"
          @click="tab=t"
          class="tab-btn text-capitalize fw-bold"
          :class="{ active: tab===t }">
          {{ t }}
        </button>
      </div>

      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border" style="color:#E85D04"></div>
      </div>

      <!-- ── Books tab ── -->
      <div v-else-if="tab==='books'">
        <div class="d-flex justify-content-between align-items-center mb-4 flex-wrap gap-3">
          <div class="d-flex align-items-center gap-3 flex-wrap">
            <span style="font-size:.88rem;color:rgba(255,255,255,.45);font-weight:600">
              {{ books.length }} books in catalog
            </span>
            <span v-if="books.filter(b=>b.stock===0).length"
                  style="font-size:.72rem;font-weight:700;padding:3px 10px;border-radius:20px;
                         background:rgba(239,68,68,.15);border:1px solid rgba(239,68,68,.3);color:#ef4444">
              {{ books.filter(b=>b.stock===0).length }} out of stock
            </span>
          </div>
          <button @click="openModal" class="btn btn-folio-primary px-4 fw-bold">
            <i class="bi bi-plus-lg me-2"></i>Add Book
          </button>
        </div>

        <div class="row g-3">
          <div v-for="book in books" :key="book.id" class="col-6 col-md-4 col-lg-3 col-xl-2">
            <div class="book-admin-card position-relative">
              <!-- Cover with sold-out overlay -->
              <div class="position-relative">
                <BookCover :book="book" />
                <div v-if="book.stock === 0"
                     class="position-absolute top-0 start-0 w-100 h-100 d-flex flex-column
                            align-items-center justify-content-center gap-2"
                     style="background:rgba(0,0,0,.65)">
                  <span style="font-size:.65rem;font-weight:700;text-transform:uppercase;letter-spacing:.08em;
                               color:#fff;background:rgba(239,68,68,.7);padding:3px 10px;border-radius:3px">
                    Sold Out
                  </span>
                  <!-- Restock shortcut on overlay -->
                  <button v-if="editingStockId !== book.id"
                    @click.stop="startEditStock(book, $event)"
                    style="font-size:.62rem;font-weight:700;text-transform:uppercase;letter-spacing:.06em;
                           color:#fff;background:rgba(232,93,4,.75);border:1px solid rgba(232,93,4,.9);
                           padding:3px 10px;border-radius:3px;cursor:pointer">
                    + Restock
                  </button>
                </div>
              </div>

              <div class="p-2">
                <p class="mb-0 line-clamp-1"
                   style="font-size:.8rem;font-weight:700;color:#fff;font-family:'DM Sans',sans-serif">
                  {{ book.title }}
                </p>
                <p class="mb-1 line-clamp-1"
                   style="font-size:.72rem;color:rgba(255,255,255,.45);font-family:'DM Sans',sans-serif">
                  {{ book.author }}
                </p>
                <div class="d-flex justify-content-between align-items-center mb-1">
                  <span style="font-size:.82rem;font-weight:700;color:#F9A826">${{ book.price }}</span>
                  <span style="font-size:.6rem;color:rgba(255,255,255,.35);text-transform:uppercase;
                               letter-spacing:.05em;border:1px solid rgba(255,255,255,.1);
                               padding:1px 5px;border-radius:3px">{{ book.category }}</span>
                </div>

                <!-- Stock row: inline editor when editing -->
                <div v-if="editingStockId===book.id"
                     class="d-flex align-items-center gap-1 mt-1" @click.stop>
                  <span style="font-size:.62rem;color:rgba(255,255,255,.35);text-transform:uppercase;
                               letter-spacing:.06em;white-space:nowrap">Stock:</span>
                  <input v-model="editingStockVal"
                    type="number" min="0"
                    @blur="saveStock(book)"
                    @keydown="stockInputKey($event, book)"
                    style="width:60px;background:#0a0a0a;border:1px solid rgba(232,93,4,.6);
                           color:#fff;font-size:.8rem;padding:2px 6px;border-radius:3px;
                           outline:none;font-family:'DM Sans',sans-serif"
                    v-focus />
                  <button @mousedown.prevent="saveStock(book)"
                    style="background:rgba(232,93,4,.8);border:none;border-radius:3px;
                           color:#fff;font-size:.65rem;padding:2px 6px;cursor:pointer;white-space:nowrap">
                    Save
                  </button>
                  <button @mousedown.prevent="editingStockId=null"
                    style="background:rgba(255,255,255,.08);border:none;border-radius:3px;
                           color:rgba(255,255,255,.5);font-size:.65rem;padding:2px 6px;cursor:pointer">
                    ✕
                  </button>
                </div>

                <!-- Stock display + edit trigger (not editing) -->
                <div v-else class="mt-1">
                  <!-- Zero stock: full-width restock button -->
                  <button v-if="book.stock === 0"
                    @click.stop="startEditStock(book, $event)"
                    style="width:100%;background:rgba(239,68,68,.12);border:1px solid rgba(239,68,68,.35);
                           border-radius:3px;color:#ef4444;font-size:.68rem;font-weight:700;
                           padding:4px 0;cursor:pointer;text-transform:uppercase;letter-spacing:.06em;
                           transition:background .15s"
                    @mouseenter="e=>e.target.style.background='rgba(239,68,68,.25)'"
                    @mouseleave="e=>e.target.style.background='rgba(239,68,68,.12)'">
                    <i class="bi bi-plus-circle me-1"></i>Add Stock
                  </button>

                  <!-- Normal stock: small inline indicator -->
                  <button v-else
                    @click.stop="startEditStock(book, $event)"
                    class="d-flex align-items-center gap-1"
                    style="background:none;border:none;padding:0;cursor:pointer"
                    title="Click to edit stock">
                    <span style="font-size:.62rem;color:rgba(255,255,255,.35);text-transform:uppercase;
                                 letter-spacing:.06em">Stock:</span>
                    <span :style="`font-size:.72rem;font-weight:700;
                                   color:${book.stock<=5?'#f97316':'rgba(255,255,255,.6)'}`">
                      {{ book.stock }}
                    </span>
                    <i class="bi bi-pencil" style="font-size:.5rem;color:rgba(255,255,255,.2)"></i>
                  </button>
                </div>
              </div>
              <button @click="deleteBook(book.id)"
                class="delete-btn position-absolute top-0 end-0 m-1">✕</button>
            </div>
          </div>
        </div>
      </div>

      <!-- ── Users tab ── -->
      <div v-else-if="tab==='users'" class="rounded-3 overflow-hidden"
           style="border:1px solid rgba(255,255,255,.07)">
        <div class="table-responsive">
          <table class="table align-middle mb-0" style="font-size:.875rem">
            <thead>
              <tr style="font-size:.68rem;text-transform:uppercase;letter-spacing:.08em">
                <th class="px-4 py-3" style="background:#0d0d0d;color:rgba(255,255,255,.4);font-weight:700;border-bottom:1px solid rgba(255,255,255,.07)">User</th>
                <th class="py-3"      style="background:#0d0d0d;color:rgba(255,255,255,.4);font-weight:700;border-bottom:1px solid rgba(255,255,255,.07)">Email</th>
                <th class="py-3"      style="background:#0d0d0d;color:rgba(255,255,255,.4);font-weight:700;border-bottom:1px solid rgba(255,255,255,.07)">Role</th>
                <th class="py-3"      style="background:#0d0d0d;color:rgba(255,255,255,.4);font-weight:700;border-bottom:1px solid rgba(255,255,255,.07)">Joined</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="user in users" :key="user.id" class="table-row-dark">
                <td class="px-4 py-3">
                  <div class="d-flex align-items-center gap-2">
                    <div class="rounded-circle d-flex align-items-center justify-content-center fw-bold"
                         style="width:36px;height:36px;background:#E85D04;font-size:.85rem;
                                flex-shrink:0;color:#fff">
                      {{ (user.avatar || user.name[0]).toUpperCase() }}
                    </div>
                    <span style="font-weight:600;color:#fff;font-family:'DM Sans',sans-serif">{{ user.name }}</span>
                  </div>
                </td>
                <td class="py-3" style="color:rgba(255,255,255,.5);font-family:'DM Sans',sans-serif">{{ user.email }}</td>
                <td class="py-3">
                  <span v-if="user.role==='admin'"
                    style="font-size:.7rem;font-weight:700;padding:3px 10px;border-radius:20px;
                           background:rgba(232,93,4,.15);border:1px solid rgba(232,93,4,.3);
                           color:#E85D04;text-transform:uppercase;letter-spacing:.05em">admin</span>
                  <span v-else
                    style="font-size:.7rem;font-weight:700;padding:3px 10px;border-radius:20px;
                           background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.12);
                           color:rgba(255,255,255,.55);text-transform:uppercase;letter-spacing:.05em">user</span>
                </td>
                <td class="py-3" style="color:rgba(255,255,255,.35);font-size:.8rem;font-family:'DM Sans',sans-serif">
                  {{ new Date(user.created_at).toLocaleDateString() }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- ── Orders tab ── -->
      <div v-else-if="tab==='orders'" class="rounded-3 overflow-hidden"
           style="border:1px solid rgba(255,255,255,.07)">
        <div class="table-responsive">
          <table class="table align-middle mb-0" style="font-size:.875rem">
            <thead>
              <tr style="font-size:.68rem;text-transform:uppercase;letter-spacing:.08em">
                <th class="px-4 py-3" style="background:#0d0d0d;color:rgba(255,255,255,.4);font-weight:700;border-bottom:1px solid rgba(255,255,255,.07)">#</th>
                <th class="py-3"      style="background:#0d0d0d;color:rgba(255,255,255,.4);font-weight:700;border-bottom:1px solid rgba(255,255,255,.07)">Items</th>
                <th class="py-3"      style="background:#0d0d0d;color:rgba(255,255,255,.4);font-weight:700;border-bottom:1px solid rgba(255,255,255,.07)">Total</th>
                <th class="py-3"      style="background:#0d0d0d;color:rgba(255,255,255,.4);font-weight:700;border-bottom:1px solid rgba(255,255,255,.07)">Status</th>
                <th class="py-3"      style="background:#0d0d0d;color:rgba(255,255,255,.4);font-weight:700;border-bottom:1px solid rgba(255,255,255,.07)">Date</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="order in orders" :key="order.id" class="table-row-dark">
                <td class="px-4 py-3" style="font-weight:700;color:#fff">#{{ order.id }}</td>
                <td class="py-3" style="color:rgba(255,255,255,.6)">{{ order.items.length }} book{{ order.items.length !== 1 ? 's' : '' }}</td>
                <td class="py-3" style="font-weight:700;color:#F9A826">${{ order.total.toFixed(2) }}</td>
                <td class="py-3">
                  <span style="font-size:.7rem;font-weight:700;padding:3px 10px;border-radius:20px;
                               background:rgba(34,197,94,.15);border:1px solid rgba(34,197,94,.3);
                               color:#22c55e;text-transform:uppercase;letter-spacing:.05em">
                    {{ order.status }}
                  </span>
                </td>
                <td class="py-3" style="color:rgba(255,255,255,.35);font-size:.8rem">
                  {{ new Date(order.created_at).toLocaleDateString() }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

    </div>
  </div>

  <!-- ── Add Book Modal ── -->
  <div v-if="showModal" class="modal-backdrop-custom" @click.self="showModal=false">
    <div class="modal-box" @click.stop>

      <div class="d-flex justify-content-between align-items-center mb-5">
        <div>
          <span class="label-caps" style="margin-bottom:4px;display:block">Catalog</span>
          <h5 class="font-heading mb-0" style="font-size:2rem;color:#fff">ADD NEW BOOK</h5>
        </div>
        <button @click="showModal=false"
          style="background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.1);
                 border-radius:4px;color:rgba(255,255,255,.5);width:36px;height:36px;
                 cursor:pointer;font-size:1.1rem;display:flex;align-items:center;justify-content:center">
          ✕
        </button>
      </div>

      <div class="row g-4">

        <!-- Left: image upload -->
        <div class="col-md-4">
          <label class="d-block mb-2" style="font-size:.7rem;font-weight:700;text-transform:uppercase;
                 letter-spacing:.1em;color:rgba(255,255,255,.45)">Book Cover</label>
          <label class="d-block position-relative" style="aspect-ratio:2/3;cursor:pointer">
            <input type="file" accept="image/*" class="d-none" @change="onImagePick" />
            <div class="w-100 h-100 rounded-3 overflow-hidden d-flex flex-column align-items-center justify-content-center"
                 :style="imagePreview ? '' : 'background:#1a1a1a;border:1px dashed rgba(255,255,255,.15)'">
              <img v-if="imagePreview" :src="imagePreview" class="w-100 h-100" style="object-fit:cover" />
              <template v-else>
                <i class="bi bi-image d-block mb-2" style="font-size:2rem;color:rgba(255,255,255,.2)"></i>
                <p style="font-size:.75rem;text-align:center;padding:0 8px;color:rgba(255,255,255,.3);margin:0">
                  Click to upload cover
                </p>
              </template>
            </div>
            <div v-if="imagePreview"
                 class="position-absolute bottom-0 start-0 end-0 d-flex align-items-center justify-content-center py-2 rounded-bottom-3"
                 style="background:rgba(0,0,0,0.7)">
              <span style="color:rgba(255,255,255,.8);font-size:.75rem;font-weight:600">
                <i class="bi bi-pencil me-1"></i>Change
              </span>
            </div>
          </label>
          <label class="d-block mt-3 mb-1" style="font-size:.7rem;font-weight:700;text-transform:uppercase;
                 letter-spacing:.1em;color:rgba(255,255,255,.45)">ISBN (optional)</label>
          <input v-model="form.isbn" type="text" placeholder="auto-loads cover"
            class="field-input" />
        </div>

        <!-- Right: fields -->
        <div class="col-md-8">
          <div class="row g-3">

            <div class="col-12">
              <label class="field-label">Title *</label>
              <input v-model="form.title" type="text" placeholder="Book title" class="field-input" />
            </div>

            <div class="col-12">
              <label class="field-label">Author *</label>
              <input v-model="form.author" type="text" placeholder="Author name" class="field-input" />
            </div>

            <div class="col-6">
              <label class="field-label">Price ($) *</label>
              <input v-model="form.price" type="number" step="0.01" min="0" placeholder="14.99" class="field-input" />
            </div>

            <div class="col-6">
              <label class="field-label">Category</label>
              <select v-model="form.category" class="field-input">
                <option v-for="c in CATEGORIES" :key="c" :value="c">{{ c }}</option>
              </select>
            </div>

            <div class="col-12">
              <label class="field-label">Description</label>
              <textarea v-model="form.description" rows="3" placeholder="Short description…"
                class="field-input" style="resize:none"></textarea>
            </div>

            <div class="col-4">
              <label class="field-label">Pages</label>
              <input v-model="form.pages" type="number" min="0" placeholder="320" class="field-input" />
            </div>

            <div class="col-4">
              <label class="field-label">Stock</label>
              <input v-model="form.stock" type="number" min="0" placeholder="100" class="field-input" />
            </div>

            <div class="col-4">
              <label class="field-label">Badge</label>
              <input v-model="form.badge" type="text" placeholder="Bestseller" class="field-input" />
            </div>

            <div class="col-12">
              <label class="field-label">Tags <span style="text-transform:none;color:rgba(255,255,255,.3)">(comma separated)</span></label>
              <input v-model="form.tags" type="text" placeholder="fiction, drama, mystery" class="field-input" />
            </div>

            <div v-if="formError" class="col-12">
              <div class="p-3 rounded-3"
                   style="background:rgba(239,68,68,.1);border:1px solid rgba(239,68,68,.3);
                          color:#fca5a5;font-size:.875rem">
                <i class="bi bi-exclamation-circle me-1"></i>{{ formError }}
              </div>
            </div>

            <div class="col-12 d-flex gap-2 justify-content-end pt-1">
              <button @click="showModal=false"
                style="background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);
                       color:rgba(255,255,255,.6);border-radius:3px;padding:.6rem 1.5rem;
                       font-weight:600;cursor:pointer;font-size:.9rem">
                Cancel
              </button>
              <button @click="submitBook" :disabled="saving"
                class="btn btn-folio-primary px-4 fw-bold">
                <span v-if="saving"><span class="spinner-border spinner-border-sm me-2"></span>Saving…</span>
                <span v-else><i class="bi bi-plus-lg me-2"></i>Add Book</span>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.line-clamp-1 { overflow:hidden;display:-webkit-box;-webkit-line-clamp:1;-webkit-box-orient:vertical }

.book-admin-card {
  background: #111;
  border: 1px solid rgba(255,255,255,.07);
  border-radius: 8px;
  overflow: hidden;
  height: 100%;
  transition: border-color .2s;
}
.book-admin-card:hover { border-color: rgba(232,93,4,.3); }

.delete-btn {
  width: 24px; height: 24px;
  padding: 0;
  background: rgba(0,0,0,.7);
  border: 1px solid rgba(255,255,255,.15);
  border-radius: 50%;
  color: rgba(255,255,255,.7);
  font-size: .65rem;
  line-height: 1;
  cursor: pointer;
  transition: background .15s;
}
.delete-btn:hover { background: rgba(239,68,68,.6); color: #fff; }

.tab-btn {
  background: none;
  border: none;
  border-bottom: 2px solid transparent;
  color: rgba(255,255,255,.35);
  padding: .6rem 1.2rem;
  font-size: .85rem;
  letter-spacing: .05em;
  cursor: pointer;
  transition: color .2s, border-color .2s;
  margin-bottom: -1px;
}
.tab-btn:hover { color: rgba(255,255,255,.7); }
.tab-btn.active { color: #fff; border-bottom-color: #E85D04; }

.table { border-collapse: collapse; background: #0a0a0a; }
.table-row-dark td { background: #0a0a0a !important; border-bottom: 1px solid rgba(255,255,255,.05); }
.table-row-dark:hover td { background: #111 !important; }

.modal-backdrop-custom {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,.8);
  z-index: 1050;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1rem;
  backdrop-filter: blur(4px);
}

.modal-box {
  background: #111;
  border: 1px solid rgba(255,255,255,.1);
  border-radius: 12px;
  padding: 2rem;
  width: 100%;
  max-width: 780px;
  max-height: 90vh;
  overflow-y: auto;
  box-shadow: 0 30px 80px rgba(0,0,0,.7);
}

.field-label {
  display: block;
  font-size: .68rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: .1em;
  color: rgba(255,255,255,.45);
  margin-bottom: 6px;
}

.field-input {
  width: 100%;
  background: #1a1a1a;
  border: 1px solid rgba(255,255,255,.1);
  color: #fff;
  padding: .7rem .9rem;
  border-radius: 4px;
  font-size: .88rem;
  outline: none;
  font-family: 'DM Sans', sans-serif;
  transition: border-color .2s;
}
.field-input:focus { border-color: rgba(232,93,4,.5); }
.field-input option { background: #1a1a1a; color: #fff; }
</style>
