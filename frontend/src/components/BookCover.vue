<script setup>
import { ref } from 'vue'

const props    = defineProps({ book: { type: Object, required: true } })
const imgError = ref(false)
</script>

<template>
  <div class="position-relative w-100" style="aspect-ratio:2/3">

    <!-- Real cover image from Open Library -->
    <img
      v-if="book.cover_url && !imgError"
      :src="book.cover_url"
      :alt="book.title"
      class="w-100 h-100 rounded-3"
      style="object-fit:cover;display:block"
      @error="imgError = true"
    />

    <!-- Gradient fallback -->
    <div
      v-else
      class="w-100 h-100 rounded-3 d-flex flex-column justify-content-end p-3"
      :style="`background:linear-gradient(145deg,${book.gradient[0]},${book.gradient[1]})`"
    >
      <!-- dark overlay so text is always readable -->
      <div style="position:absolute;inset:0;border-radius:inherit;
                  background:linear-gradient(to top,rgba(0,0,0,.7) 0%,rgba(0,0,0,.1) 60%)"></div>
      <p class="mb-0 position-relative"
         style="font-family:'DM Sans',sans-serif;font-weight:700;color:#fff;
                font-size:0.82rem;line-height:1.3;text-shadow:0 1px 4px rgba(0,0,0,.8)">
        {{ book.title }}</p>
      <p class="mb-0 mt-1 position-relative"
         style="font-family:'DM Sans',sans-serif;font-size:0.68rem;color:rgba(255,255,255,.85)">
        {{ book.author }}</p>
    </div>

    <!-- Badge overlay -->
    <span v-if="book.badge"
      class="badge-folio position-absolute top-0 start-0 m-2"
      style="font-size:0.6rem;z-index:2">
      {{ book.badge }}
    </span>
  </div>
</template>
