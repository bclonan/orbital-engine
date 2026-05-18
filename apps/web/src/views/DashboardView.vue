<script setup lang="ts">
import { computed, onMounted, ref } from "vue";

import MetricCard from "../components/MetricCard.vue";
import OrbitBadge from "../components/OrbitBadge.vue";
import { api, type OverviewSnapshot } from "../services/api";

const snapshot = ref<OverviewSnapshot | null>(null);
const loading = ref(true);
const error = ref("");

onMounted(async () => {
  loading.value = true;
  error.value = "";
  try {
    snapshot.value = await api.overview();
  } catch (err) {
    error.value = err instanceof Error ? err.message : "Unable to load overview.";
  } finally {
    loading.value = false;
  }
});

const compressionMetric = computed(() =>
  snapshot.value?.benchmark?.metrics.find((metric) => metric.name === "compression_ratio"),
);

const replayMetric = computed(() =>
  snapshot.value?.benchmark?.metrics.find((metric) => metric.name === "replay_exactness"),
);
</script>

<template>
  <section class="page" v-if="loading">
    <article class="hero-card">
      <span class="section-label">Program View</span>
      <h2 class="hero-title">Loading runtime overview</h2>
      <p class="page-copy">Fetching the latest dataset snapshot, receipts, and benchmark metrics.</p>
    </article>
  </section>

  <section class="page" v-else-if="error">
    <article class="hero-card">
      <span class="section-label">Program View</span>
      <h2 class="hero-title">Overview unavailable</h2>
      <p class="page-copy">{{ error }}</p>
    </article>
  </section>

  <section class="page" v-else-if="snapshot">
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
        <MetricCard
          title="Replay Exactness"
          :value="replayMetric?.value ?? 'n/a'"
          detail="Benchmark-first replay guarantee for structured traces."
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
              {{ orbit.member_row_ids.length }} rows, {{ orbit.feeder_count }} feeder templates, confidence
              {{ orbit.confidence }}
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

    <article class="panel">
      <span class="section-label">Governance</span>
      <h3 class="section-title">Latest promotions</h3>
      <div class="row-grid">
        <article class="metric-card" v-for="promotion in snapshot.promotions.slice(0, 3)" :key="promotion.id">
          <span class="metric-title">{{ promotion.status }}</span>
          <strong class="metric-value">{{ promotion.orbit_id ?? "dataset scope" }}</strong>
          <p class="metric-detail">{{ promotion.note }}</p>
        </article>
        <article class="metric-card" v-if="snapshot.promotions.length === 0">
          <span class="metric-title">No promotions yet</span>
          <p class="metric-detail">Use the governance view to approve a graph family or dataset configuration.</p>
        </article>
      </div>
    </article>
  </section>
</template>
