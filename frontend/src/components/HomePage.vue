<script setup>
import { api, auth } from '@/api'
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import BookCover from '@/components/BookCover.vue'

const router   = useRouter()
const featured = ref([])
const loading  = ref(true)
const searchQ  = ref('')
const addedId  = ref(null)

// ── Refs for animated elements ─────────────────────
const canvasRef   = ref(null)
const heroRef     = ref(null)
const bookStackRef = ref(null)
const blob1Ref    = ref(null)
const blob2Ref    = ref(null)
const booksRef    = ref(null)
const statsRef    = ref(null)

// Title words — each animates in with a stagger
const titleWords = ref([
  { text: 'DISCOVER', visible: false },
  { text: 'YOUR',     visible: false },
  { text: 'STORY',    visible: false, gold: true },
])

// Stat counters
const stats = ref([
  { target: 20,  display: '0',   suffix: '+', label: 'Books in Catalog',   icon: 'bi-books' },
  { target: null, display: 'AI', suffix: '',  label: 'Image Recognition',   icon: 'bi-camera-fill' },
  { target: null, display: 'LLM', suffix: '', label: 'Groq Powered',         icon: 'bi-robot' },
  { target: null, display: '7',  suffix: 'd', label: 'Session Duration',    icon: 'bi-shield-check' },
])

// ── Particle canvas ────────────────────────────────
let rafId = null

function initParticles(canvas) {
  let stopped = false
  const ctx = canvas.getContext('2d')
  let W = canvas.width  = canvas.offsetWidth
  let H = canvas.height = canvas.offsetHeight

  const onResize = () => {
    W = canvas.width  = canvas.offsetWidth
    H = canvas.height = canvas.offsetHeight
  }
  window.addEventListener('resize', onResize)

  function mkEmber() {
    const side = Math.random() < 0.5 ? 'left' : 'bottom'
    return {
      x: side === 'bottom' ? Math.random() * W : (Math.random() < 0.5 ? -5 : W + 5),
      y: side === 'bottom' ? H + 5 : H * 0.3 + Math.random() * H * 0.7,
      vx: (Math.random() - 0.5) * 0.8,
      vy: -(0.6 + Math.random() * 1.8),
      r: 0.6 + Math.random() * 2.4,
      life: Math.random() * 60,
      maxLife: 80 + Math.random() * 60,
      hue: 18 + Math.random() * 28,
      sat: 90 + Math.random() * 10,
      lit: 58 + Math.random() * 22,
      tail: [],
    }
  }

  const embers = Array.from({ length: 70 }, mkEmber)

  function tick() {
    if (stopped) return
    ctx.clearRect(0, 0, W, H)
    for (const p of embers) {
      p.life++
      p.x  += p.vx + Math.sin(p.life * 0.04) * 0.3
      p.y  += p.vy
      p.vy *= 0.999

      // store tail
      p.tail.push({ x: p.x, y: p.y })
      if (p.tail.length > 6) p.tail.shift()

      const progress = p.life / p.maxLife
      const alpha = Math.min(progress / 0.12, 1) * (1 - Math.max(progress - 0.65, 0) / 0.35)

      if (alpha > 0) {
        // draw tail
        for (let t = 0; t < p.tail.length - 1; t++) {
          const ta = (t / p.tail.length) * alpha * 0.35
          ctx.beginPath()
          ctx.arc(p.tail[t].x, p.tail[t].y, p.r * (t / p.tail.length) * 0.7, 0, Math.PI * 2)
          ctx.fillStyle = `hsla(${p.hue},${p.sat}%,${p.lit}%,${ta})`
          ctx.fill()
        }
        // draw ember body with glow
        ctx.save()
        ctx.shadowBlur  = 8
        ctx.shadowColor = `hsla(${p.hue},100%,70%,${alpha})`
        ctx.beginPath()
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2)
        ctx.fillStyle = `hsla(${p.hue},${p.sat}%,${p.lit}%,${alpha * 0.9})`
        ctx.fill()
        ctx.restore()
      }

      if (p.life >= p.maxLife || p.y < -12) {
        Object.assign(p, mkEmber())
        p.life = 0
        p.tail = []
      }
    }
    rafId = requestAnimationFrame(tick)
  }
  tick()
  return () => { stopped = true; cancelAnimationFrame(rafId); window.removeEventListener('resize', onResize) }
}

// ── Mouse parallax ─────────────────────────────────
let lastX = 0, lastY = 0
function onMouseMove(e) {
  const dx = e.clientX / window.innerWidth  - 0.5
  const dy = e.clientY / window.innerHeight - 0.5
  lastX += (dx - lastX) * 0.06
  lastY += (dy - lastY) * 0.06
  if (bookStackRef.value)
    bookStackRef.value.style.transform = `translate(${lastX * 28}px, ${lastY * 18}px)`
  if (blob1Ref.value)
    blob1Ref.value.style.transform = `translate(${lastX * -40}px, ${lastY * -28}px)`
  if (blob2Ref.value)
    blob2Ref.value.style.transform = `translate(${lastX *  30}px, ${lastY *  22}px)`
}

// ── Scanline animation across hero ────────────────
const scanRef = ref(null)
function startScanloop() {
  const el = scanRef.value
  if (!el) return
  function loop() {
    el.style.transition = 'none'
    el.style.top = '-2%'
    el.style.opacity = '0'
    requestAnimationFrame(() => {
      el.style.transition = 'top 2.8s linear, opacity .3s'
      el.style.opacity = '1'
      el.style.top = '102%'
    })
  }
  loop()
  return setInterval(loop, 5000)
}

// ── IntersectionObserver for card entrance ─────────
let cardObserver = null
function observeCards() {
  cardObserver?.disconnect()
  cardObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('card-visible')
        cardObserver.unobserve(entry.target)
      }
    })
  }, { threshold: 0.12 })
  document.querySelectorAll('.book-card-wrap').forEach((el, i) => {
    el.style.animationDelay = `${i * 0.07}s`
    cardObserver.observe(el)
  })
}

// ── Stat counter animation ─────────────────────────
function animateCount(stat) {
  if (stat.target === null) return
  let current = 0
  const step = () => {
    current = Math.min(current + 1, stat.target)
    stat.display = String(current)
    if (current < stat.target) requestAnimationFrame(step)
  }
  requestAnimationFrame(step)
}

let scanInterval = null
let particleCleanup = null

onMounted(async () => {
  // 1. Title reveal stagger
  titleWords.value.forEach((w, i) => {
    setTimeout(() => { w.visible = true }, 150 + i * 200)
  })

  // 2. Particle system
  if (canvasRef.value) particleCleanup = initParticles(canvasRef.value)

  // 3. Scanline loop
  await nextTick()
  scanInterval = startScanloop()

  // 4. Mouse parallax
  window.addEventListener('mousemove', onMouseMove)

  // 5. Fetch books
  try { featured.value = await api('/books/featured') }
  catch {} finally { loading.value = false }

  // 6. Book card entrance after render
  await nextTick()
  observeCards()

  // 7. Stat counters via IntersectionObserver
  if (statsRef.value) {
    const so = new IntersectionObserver(entries => {
      if (entries[0].isIntersecting) {
        stats.value.forEach(s => animateCount(s))
        so.disconnect()
      }
    }, { threshold: 0.5 })
    so.observe(statsRef.value)
  }
})

onUnmounted(() => {
  particleCleanup?.()
  clearInterval(scanInterval)
  window.removeEventListener('mousemove', onMouseMove)
  cardObserver?.disconnect()
})

async function addToCart(bookId) {
  if (!auth.token) return router.push('/')
  try {
    await api('/cart', { method: 'POST', body: JSON.stringify({ book_id: bookId }) })
    window.dispatchEvent(new Event('cart-updated'))
    addedId.value = bookId
    setTimeout(() => addedId.value = null, 1500)
  } catch (e) { alert(e.message) }
}

function goSearch() {
  if (searchQ.value.trim())
    router.push({ path: '/browse', query: { search: searchQ.value.trim() } })
}
</script>

<template>
  <div style="background:#080808;min-height:100vh">

    <!-- ═══════════════ HERO ═══════════════════════════ -->
    <section ref="heroRef" class="position-relative overflow-hidden"
             style="min-height:94vh;display:flex;align-items:center">

      <!-- Atmospheric blobs (parallax targets) -->
      <div ref="blob1Ref" class="position-absolute"
           style="width:700px;height:700px;top:-200px;left:-150px;
                  background:radial-gradient(circle,rgba(232,93,4,.1) 0%,transparent 65%);
                  pointer-events:none;will-change:transform;transition:transform .1s ease"></div>
      <div ref="blob2Ref" class="position-absolute"
           style="width:500px;height:500px;bottom:-100px;right:-80px;
                  background:radial-gradient(circle,rgba(249,168,38,.07) 0%,transparent 65%);
                  pointer-events:none;will-change:transform;transition:transform .1s ease"></div>

      <!-- Grid overlay -->
      <div class="position-absolute w-100 h-100" style="
           background-image:linear-gradient(rgba(232,93,4,.025) 1px,transparent 1px),
                            linear-gradient(90deg,rgba(232,93,4,.025) 1px,transparent 1px);
           background-size:70px 70px;pointer-events:none"></div>

      <!-- Particle canvas -->
      <canvas ref="canvasRef" class="position-absolute w-100 h-100"
              style="top:0;left:0;pointer-events:none;opacity:.8"></canvas>

      <!-- Scanline sweep -->
      <div ref="scanRef" class="position-absolute w-100" style="
           height:1px;top:-2%;
           background:linear-gradient(90deg,transparent,rgba(232,93,4,.6),rgba(255,200,100,.8),rgba(232,93,4,.6),transparent);
           box-shadow:0 0 12px 2px rgba(232,93,4,.4);
           pointer-events:none;z-index:5;opacity:0"></div>

      <div class="container position-relative" style="z-index:2">
        <div class="row align-items-center g-5">

          <!-- LEFT — Animated title & CTAs -->
          <div class="col-lg-6">
            <div style="animation:fade-up .6s ease .05s both">
              <span class="label-caps d-inline-flex align-items-center gap-2 mb-4">
                <span style="width:28px;height:1px;background:var(--orange);display:inline-block;
                             animation:fade-up .4s ease .1s both"></span>
                AI-Powered Book Store
              </span>
            </div>

            <!-- Word-by-word reveal title -->
            <h1 class="font-heading mb-4" style="font-size:clamp(3.8rem,9vw,7.5rem);line-height:.92;overflow:hidden">
              <span v-for="(w, i) in titleWords" :key="i"
                    class="d-block"
                    :style="[
                      { display:'block', overflow:'hidden', lineHeight:'.96' },
                      w.gold ? { color:'var(--orange)', textShadow:'0 0 50px rgba(232,93,4,.5)' } : { color:'#fff' }
                    ]">
                <span :style="w.visible
                  ? 'animation:word-reveal .7s cubic-bezier(.22,1,.36,1) both'
                  : 'opacity:0;clip-path:inset(0 100% 0 0)'">
                  {{ w.text }}
                </span>
              </span>
            </h1>

            <p style="color:rgba(255,255,255,.48);font-size:1.05rem;max-width:400px;line-height:1.7;
                       animation:fade-up .6s ease .7s both;opacity:0;animation-fill-mode:both">
              Browse thousands of books, upload a photo to identify any book instantly,
              or get AI-powered picks tailored to you.
            </p>

            <div class="d-flex gap-3 flex-wrap"
                 style="animation:fade-up .6s ease .95s both;opacity:0;animation-fill-mode:both">
              <RouterLink to="/browse" class="btn btn-folio-primary btn-lg px-5 py-3 fw-bold">
                Browse Books
              </RouterLink>
              <RouterLink to="/ai-search"
                class="btn btn-lg px-5 py-3 fw-bold d-flex align-items-center gap-2"
                style="background:transparent;border:1px solid rgba(255,255,255,.2);color:rgba(255,255,255,.85);
                       border-radius:3px;text-transform:uppercase;letter-spacing:.06em;font-size:.875rem;
                       transition:all .25s">
                <i class="bi bi-camera"></i> AI Search
              </RouterLink>
            </div>
          </div>

          <!-- RIGHT — Floating book stack with parallax -->
          <div class="col-lg-6 d-flex justify-content-center"
               style="animation:fade-up .8s ease .3s both;opacity:0;animation-fill-mode:both">
            <div ref="bookStackRef" class="position-relative"
                 style="width:340px;height:370px;will-change:transform;transition:transform .08s ease">

              <!-- Radial glow behind stack -->
              <div class="position-absolute" style="
                   width:300px;height:300px;top:50%;left:50%;transform:translate(-50%,-50%);
                   background:radial-gradient(circle,rgba(232,93,4,.2) 0%,transparent 70%);
                   filter:blur(30px);animation:glow-pulse 3s ease-in-out infinite"></div>

              <!-- Book 1 — back left, floats -->
              <div class="position-absolute rounded-2 overflow-hidden"
                   style="width:178px;height:234px;bottom:8px;left:8px;
                          box-shadow:0 24px 60px rgba(0,0,0,.7),0 0 0 1px rgba(124,58,237,.3);
                          animation:float-loop 6s ease-in-out infinite"
                   :style="`background:linear-gradient(145deg,${featured[0]?.gradient?.[0]??'#7C3AED'},${featured[0]?.gradient?.[1]??'#3B0764'})`">
                <img v-if="featured[0]?.cover_url"
                     :src="featured[0].cover_url"
                     style="width:100%;height:100%;object-fit:cover;display:block"
                     @error="e=>e.target.style.display='none'" />
              </div>

              <!-- Book 2 — middle, floats offset -->
              <div class="position-absolute rounded-2 overflow-hidden"
                   style="width:178px;height:234px;bottom:28px;left:62px;
                          box-shadow:0 24px 60px rgba(232,93,4,.35),0 0 0 1px rgba(232,93,4,.25);
                          animation:float-loop2 5.5s ease-in-out .5s infinite"
                   :style="`background:linear-gradient(145deg,${featured[1]?.gradient?.[0]??'#E85D04'},${featured[1]?.gradient?.[1]??'#7C2D12'})`">
                <img v-if="featured[1]?.cover_url"
                     :src="featured[1].cover_url"
                     style="width:100%;height:100%;object-fit:cover;display:block"
                     @error="e=>e.target.style.display='none'" />
              </div>

              <!-- Book 3 — front featured, floats -->
              <div class="position-absolute rounded-2 overflow-hidden d-flex flex-column justify-content-end"
                   style="width:178px;height:234px;bottom:48px;left:102px;
                          border:1px solid rgba(232,93,4,.3);
                          box-shadow:0 24px 70px rgba(0,0,0,.8),0 0 30px rgba(232,93,4,.15);
                          animation:float-loop3 7s ease-in-out 1s infinite"
                   :style="`background:linear-gradient(145deg,${featured[2]?.gradient?.[0]??'#1c1c2e'},${featured[2]?.gradient?.[1]??'#0f0f1a'})`">
                <img v-if="featured[2]?.cover_url"
                     :src="featured[2].cover_url"
                     class="position-absolute top-0 start-0 w-100 h-100"
                     style="object-fit:cover;display:block"
                     @error="e=>e.target.style.display='none'" />
                <!-- Title overlay at bottom -->
                <div class="position-relative p-3"
                     style="background:linear-gradient(transparent,rgba(0,0,0,.85));z-index:1">
                  <p class="font-heading text-white fw-bold mb-0"
                     style="font-size:.9rem;line-height:1.2">
                    {{ featured[2]?.title ?? 'Atomic Habits' }}
                  </p>
                  <p class="mb-0 mt-1" style="color:rgba(255,255,255,.45);font-size:.65rem">
                    {{ featured[2]?.author ?? 'James Clear' }}
                  </p>
                </div>
              </div>

              <!-- Floating badge -->
              <div class="position-absolute d-flex align-items-center gap-2 px-3 py-2"
                   style="bottom:-4px;right:-8px;
                          background:linear-gradient(135deg,#F97316,#C84B03);
                          border-radius:20px;font-size:.72rem;font-weight:700;color:#fff;
                          box-shadow:0 4px 24px rgba(232,93,4,.5);
                          animation:glow-pulse 2.2s ease-in-out infinite">
                <i class="bi bi-camera-fill"></i> Scan any book
              </div>
            </div>
          </div>
        </div>

        <!-- Search bar -->
        <div class="row justify-content-center mt-5 pt-2"
             style="animation:fade-up .6s ease 1.1s both;opacity:0;animation-fill-mode:both">
          <div class="col-lg-7">
            <div class="d-flex"
                 style="border:1px solid rgba(232,93,4,.3);border-radius:4px;overflow:hidden;
                        box-shadow:0 0 50px rgba(232,93,4,.08)">
              <span style="padding:0 1.1rem;background:#111;display:flex;align-items:center">
                <i class="bi bi-search" style="color:rgba(255,255,255,.35)"></i>
              </span>
              <input v-model="searchQ" @keydown.enter="goSearch" type="text"
                placeholder="Search title, author, genre…"
                style="flex:1;background:#111;border:none;color:#fff;font-size:.95rem;
                       padding:.88rem .5rem;outline:none" />
              <button @click="goSearch" class="btn btn-folio-primary px-5 fw-bold"
                      style="border-radius:0;font-size:.82rem">Search</button>
            </div>
          </div>
        </div>
      </div>

      <!-- Bottom vignette -->
      <div class="position-absolute bottom-0 w-100" style="
           height:140px;
           background:linear-gradient(transparent,#080808);
           pointer-events:none"></div>
    </section>

    <!-- ═══════════════ STATS ══════════════════════════ -->
    <div class="section-line"></div>
    <section ref="statsRef" style="padding:36px 0">
      <div class="container">
        <div class="row text-center g-4">
          <div v-for="(s, i) in stats" :key="s.label" class="col-6 col-md-3">
            <i :class="['bi', s.icon]"
               :style="`font-size:1.3rem;color:rgba(232,93,4,.55);
                        animation:glow-pulse ${2 + i * 0.4}s ease-in-out ${i * 0.3}s infinite`"></i>
            <p class="font-heading mb-0 mt-2"
               style="color:var(--gold);font-size:2.2rem;line-height:1;
                      animation:stat-pop .6s ease both">
              {{ s.display }}{{ s.suffix }}
            </p>
            <p class="mb-0 mt-1 label-caps" style="color:rgba(255,255,255,.3);letter-spacing:.1em;font-size:.62rem">
              {{ s.label }}
            </p>
          </div>
        </div>
      </div>
    </section>
    <div class="section-line"></div>

    <!-- ═══════════════ FEATURED ═══════════════════════ -->
    <section style="padding:80px 0">
      <div class="container">
        <div class="d-flex justify-content-between align-items-end mb-5">
          <div>
            <span class="label-caps d-flex align-items-center gap-2 mb-2">
              <span style="width:24px;height:1px;background:var(--orange);display:inline-block"></span>
              Top Picks
            </span>
            <h2 class="font-heading mb-0" style="font-size:clamp(2.2rem,5vw,4.5rem);color:#fff;line-height:1">
              FEATURED BOOKS
            </h2>
          </div>
          <RouterLink to="/browse"
            class="label-caps text-decoration-none d-flex align-items-center gap-1"
            style="color:rgba(255,255,255,.35);transition:color .2s"
            @mouseenter="e=>e.currentTarget.style.color='var(--orange)'"
            @mouseleave="e=>e.currentTarget.style.color='rgba(255,255,255,.35)'">
            View All <i class="bi bi-arrow-right ms-1"></i>
          </RouterLink>
        </div>

        <!-- Loading skeletons -->
        <div v-if="loading" class="row g-4">
          <div v-for="i in 6" :key="i" class="col-6 col-md-4 col-lg-2">
            <div class="rounded-2 bg-surface" style="height:290px;animation:pulse 1.4s infinite"></div>
          </div>
        </div>

        <!-- Book grid — each card wrapped for IntersectionObserver -->
        <div v-else class="row g-4" ref="booksRef">
          <div v-for="(book, i) in featured" :key="book.id"
               class="col-6 col-md-4 col-lg-2 book-card-wrap"
               style="opacity:0">
            <div class="book-card rounded-2 overflow-hidden h-100"
                 style="border:1px solid rgba(255,255,255,.06)"
                 @click="router.push(`/books/${book.id}`)">
              <BookCover :book="book" />
              <div class="p-3">
                <p class="mb-1 line-clamp-1"
                   style="font-size:0.84rem;font-weight:700;color:#ffffff;font-family:'DM Sans',sans-serif;line-height:1.3">
                  {{ book.title }}</p>
                <p class="mb-2 line-clamp-1"
                   style="font-size:0.76rem;color:rgba(255,255,255,.65);font-family:'DM Sans',sans-serif">
                  {{ book.author }}</p>
                <div class="d-flex justify-content-between align-items-center mb-2">
                  <span style="color:#F9A826;font-size:.75rem">{{ '★'.repeat(Math.round(book.rating)) }}</span>
                  <span style="font-size:.9rem;font-weight:700;color:#F9A826">${{ book.price }}</span>
                </div>
                <button v-if="auth.token" @click.stop="addToCart(book.id)"
                  class="btn btn-sm w-100 fw-semibold"
                  :class="addedId===book.id ? 'btn-success' : 'btn-folio-dark'"
                  style="font-size:.75rem;border-radius:3px">
                  <span v-if="addedId===book.id"><i class="bi bi-check-lg me-1"></i>Added!</span>
                  <span v-else><i class="bi bi-bag-plus me-1"></i>Add to Cart</span>
                </button>
                <RouterLink v-else to="/"
                  class="btn btn-sm w-100 text-decoration-none btn-folio-dark"
                  style="font-size:.75rem;border-radius:3px">Sign in to Buy</RouterLink>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- ═══════════════ AI CTA ═════════════════════════ -->
    <section style="padding:80px 0;position:relative;overflow:hidden">
      <div class="position-absolute w-100 h-100" style="top:0;left:0;
           background:radial-gradient(ellipse at center,rgba(232,93,4,.09) 0%,transparent 68%);
           pointer-events:none"></div>
      <div class="section-line"></div>
      <div class="container text-center py-5 position-relative" style="z-index:1">
        <div class="d-inline-flex align-items-center justify-content-center mb-5"
             style="width:84px;height:84px;
                    background:rgba(232,93,4,.1);
                    border:1px solid rgba(232,93,4,.3);
                    border-radius:50%;
                    animation:glow-pulse 2s ease-in-out infinite,
                               stat-pop .7s ease .2s both">
          <i class="bi bi-camera" style="font-size:2rem;color:var(--orange)"></i>
        </div>

        <h2 class="font-heading text-white mb-3" style="font-size:clamp(2.5rem,7vw,5.5rem);line-height:.95;
             animation:fade-up .6s ease .1s both">
          SEE A BOOK?<br>
          <span style="color:var(--orange);text-shadow:0 0 40px rgba(232,93,4,.5)">SNAP IT.</span>
        </h2>
        <p class="mb-5" style="color:rgba(255,255,255,.42);font-size:1rem;max-width:360px;margin:auto;
             line-height:1.7;animation:fade-up .6s ease .25s both">
          Upload any photo — our AI identifies the book, describes it, and checks if it's in stock.
        </p>
        <RouterLink to="/ai-search" class="btn btn-folio-primary btn-lg px-5 py-3 fw-bold"
          style="animation:fade-up .6s ease .4s both">
          Try AI Search <i class="bi bi-arrow-right ms-2"></i>
        </RouterLink>
      </div>
      <div class="section-line mt-0"></div>
    </section>

  </div>
</template>

<style scoped>
.line-clamp-1 { overflow:hidden;display:-webkit-box;-webkit-line-clamp:1;-webkit-box-orient:vertical }
/* Card entrance — class added by IntersectionObserver */
.book-card-wrap.card-visible {
  animation: card-rise .55s cubic-bezier(.22,1,.36,1) both;
}
@keyframes card-rise {
  from { opacity:0; transform:translateY(28px) scale(.97); }
  to   { opacity:1; transform:translateY(0)    scale(1);   }
}
</style>
