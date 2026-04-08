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
      <span class="section-label">Benchmark Center</span>
      <h2 class="hero-title">{{ snapshot.benchmark.suite_name }}</h2>
      <p class="page-copy">
        v2 turns benchmarking into the center of the product, so this view tracks pass or watch thresholds, baseline families, and benchmark notes.
      </p>
    </article>

    <div class="metric-grid">
      <MetricCard
        v-for="metric in snapshot.benchmark.metrics"
        :key="metric.name"
        :title="metric.name"
        :value="metric.value"
        :detail="metric.detail"
        :tone="metric.status === 'pass' ? 'default' : 'warm'"
      />
    </div>

    <article class="table-card">
      <span class="table-caption">Baseline Scorecards</span>
      <table>
        <thead>
          <tr>
            <th>Family</th>
            <th>Precision</th>
            <th>Latency ms</th>
            <th>Notes</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="card in snapshot.benchmark.scorecards" :key="card.family">
            <td>{{ card.family }}</td>
            <td>{{ card.retrieval_precision }}</td>
            <td>{{ card.avg_latency_ms }}</td>
            <td>{{ card.notes.join(" ") }}</td>
          </tr>
        </tbody>
      </table>
    </article>

    <article class="panel">
      <span class="section-label">Notes</span>
      <h3 class="section-title">Interpretation</h3>
      <p class="page-copy" v-for="note in snapshot.benchmark.notes" :key="note">{{ note }}</p>
    </article>
  </section>
</template>
