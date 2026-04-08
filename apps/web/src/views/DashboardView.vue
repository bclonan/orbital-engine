<script setup lang="ts">
import { computed, onMounted, ref } from "vue";

import MetricCard from "../components/MetricCard.vue";
import OrbitBadge from "../components/OrbitBadge.vue";
import { api, type OverviewSnapshot } from "../services/api";

const snapshot = ref<OverviewSnapshot | null>(null);

onMounted(async () => {
  snapshot.value = await api.overview();
});

const compressionMetric = computed(() =>
  snapshot.value?.benchmark?.metrics.find((metric) => metric.name === "compression_ratio"),
);
</script>

<template>
  <section class="page" v-if="snapshot">
    <article class="hero-card">
      <span class="section-label">Program View</span>
      <h2 class="hero-title">{{ snapshot.dataset.name }}</h2>
      <p class="page-copy">{{ snapshot.dataset.description }}</p>
      <div class="stats-grid">
        <MetricCard
          title="Orbit Classes"
          :value="snapshot.orbit_classes.length"
          detail="Dominant canonical terminal components discovered from the seed dataset."
        />
        <MetricCard
          title="Rows Indexed"
          :value="snapshot.dataset.row_count"
          detail="Every row is stored as a phase-aware row spec instead of raw memory only."
        />
        <MetricCard
          title="F19 Rank"
          :value="snapshot.reconstruction.rank"
          detail="Exact modular reconstruction rank for the seeded block."
        />
        <MetricCard
          title="Compression"
          :value="compressionMetric?.value ?? 'n/a'"
          detail="Canonical orbit storage versus raw row surface."
          tone="warm"
        />
      </div>
    </article>

    <div class="split">
      <article class="panel">
        <span class="section-label">Orbit Summary</span>
        <h3 class="section-title">Canonical families</h3>
        <div class="orbit-grid">
          <article class="metric-card" v-for="orbit in snapshot.orbit_classes" :key="orbit.id">
            <OrbitBadge :label="`period ${orbit.period}`" :accent="orbit.terminal_type === 'sink' ? 'sink' : 'cycle'" />
            <strong class="metric-value">{{ orbit.nodes.join(" -> ") }}</strong>
            <p class="metric-detail">
              {{ orbit.member_row_ids.length }} rows, {{ orbit.feeder_count }} feeder templates
            </p>
          </article>
        </div>
      </article>

      <article class="panel">
        <span class="section-label">Run History</span>
        <h3 class="section-title">Recent receipts</h3>
        <div class="row-grid">
          <article class="metric-card" v-for="run in snapshot.recent_runs" :key="run.id">
            <span class="metric-title">{{ run.kind }}</span>
            <strong class="metric-value mono">{{ run.id }}</strong>
            <p class="metric-detail">{{ run.summary }}</p>
          </article>
        </div>
      </article>
    </div>
  </section>
</template>

