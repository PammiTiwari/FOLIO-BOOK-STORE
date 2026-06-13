<script setup>
import { useRoute } from 'vue-router'
import NavBar from '@/components/NavBar.vue'

const route    = useRoute()
const hideNav  = ['Login', 'Register']
</script>

<template>
  <div class="min-vh-100" style="background:#080808">
    <NavBar v-if="!hideNav.includes(route.name)" />
    <RouterView />
  </div>
</template>
