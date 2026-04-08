<script setup lang="ts">
import { onMounted, ref } from "vue";

import OrbitBadge from "../components/OrbitBadge.vue";
import { api, type OverviewSnapshot } from "../services/api";

const snapshot = ref<OverviewSnapshot | null>(null);

onMounted(async () => {
  snapshot.value = await api.overview();
});
</script>

<template>
  <section class="page" v-if="snapshot">
    <article class="hero-card">
      <span class="section-label">Orbit Graph Explorer</span>
      <h2 class="hero-title">Canonical terminal components</h2>
      <p class="page-copy">
        Equivalent cycles are rotated into canonical signatures so row membership, feeders, and
        phase offsets stay stable no matter how the sequence enters the orbit.
      </p>
    </article>

    <div class="orbit-grid">
      <article class="panel" v-for="orbit in snapshot.orbit_classes" :key="orbit.id">
        <OrbitBadge :label="orbit.label" :accent="orbit.terminal_type === 'sink' ? 'sink' : 'cycle'" />
        <h3>{{ orbit.id }}</h3>
        <p class="page-copy mono">{{ orbit.nodes.join(" -> ") }}</p>
        <p class="page-copy">
          Members: {{ orbit.member_row_ids.join(", ") }}<br />
          Feeders: {{ orbit.feeder_count }}<br />
          Confidence: {{ orbit.confidence }}
        </p>
      </article>
    </div>
  </section>
</template>
