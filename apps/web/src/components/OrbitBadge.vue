<script setup lang="ts">
defineProps<{
  label: string;
  accent?: "cycle" | "sink";
}>();
</script>

<template>
  <span class="orbit-badge" :class="accent ?? 'cycle'">{{ label }}</span>
</template>

