<script setup lang="ts">
import { onMounted, ref } from "vue";

import MetricCard from "../components/MetricCard.vue";
import { api, type OverviewSnapshot } from "../services/api";

const snapshot = ref<OverviewSnapshot | null>(null);

onMounted(async () => {
  snapshot.value = await api.overview();
});
</script>

<template>
  <section class="page" v-if="snapshot?.benchmark">
    <article class="hero-card">
      <span class="section-label">Benchmark Dashboard</span>
      <h2 class="hero-title">Seeded acceptance signals</h2>
      <p class="page-copy">
        This harness compares storage compression, exact replay, hybrid retrieval lift, and anomaly
        coverage on the current dataset snapshot.
      </p>
    </article>

    <div class="metric-grid">
      <MetricCard
        v-for="metric in snapshot.benchmark.metrics"
        :key="metric.name"
        :title="metric.name"
        :value="metric.value"
        :detail="`Target ${metric.target ?? 'n/a'} · ${metric.status}`"
        :tone="metric.status === 'pass' ? 'default' : 'warm'"
      />
    </div>

    <article class="panel">
      <span class="section-label">Notes</span>
      <h3 class="section-title">Interpretation</h3>
      <p class="page-copy" v-for="note in snapshot.benchmark.notes" :key="note">{{ note }}</p>
    </article>
  </section>
</template>
