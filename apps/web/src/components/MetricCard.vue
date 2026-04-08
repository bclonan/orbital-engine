<script setup lang="ts">
defineProps<{
  title: string;
  value: string | number;
  detail: string;
  tone?: "default" | "warm";
}>();
</script>

<template>
  <article class="metric-card" :class="tone ?? 'default'">
    <span class="metric-title">{{ title }}</span>
    <strong class="metric-value">{{ value }}</strong>
    <p class="metric-detail">{{ detail }}</p>
  </article>
</template>

