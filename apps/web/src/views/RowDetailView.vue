<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { useRoute } from "vue-router";

import OrbitBadge from "../components/OrbitBadge.vue";
import { api, type OverviewSnapshot } from "../services/api";

const route = useRoute();
const snapshot = ref<OverviewSnapshot | null>(null);

onMounted(async () => {
  snapshot.value = await api.overview();
});

const row = computed(() =>
  snapshot.value?.row_specs.find((item) => item.row_id === route.params.id),
);
</script>

<template>
  <section class="page" v-if="row">
    <article class="hero-card">
      <span class="section-label">Row Inspector</span>
      <h2 class="hero-title">{{ row.label }}</h2>
      <p class="page-copy">
        Prefix-to-orbit contract with phase-aware replay metadata and anomaly context.
      </p>
    </article>

    <div class="split">
      <article class="panel">
        <OrbitBadge
          :label="row.terminal_component"
          :accent="row.cycle.length === 1 ? 'sink' : 'cycle'"
        />
        <h3>Prefix</h3>
        <p class="mono">{{ row.prefix.join(" -> ") || "direct entry" }}</p>
        <h3>Terminal cycle</h3>
        <p class="mono">{{ row.cycle.join(" -> ") }}</p>
      </article>

      <article class="panel">
        <h3>Execution metadata</h3>
        <p class="page-copy">Phase offset: {{ row.phase_offset }}</p>
        <p class="page-copy">Convergence length: {{ row.convergence_length }}</p>
        <p class="page-copy">Confidence: {{ row.confidence }}</p>
        <p class="page-copy">Anomaly score: {{ row.anomaly_score }}</p>
        <p class="page-copy">Reason: {{ row.anomaly_reason }}</p>
      </article>
    </div>

    <article class="panel">
      <span class="section-label">Raw Sequence</span>
      <p class="mono">{{ row.sequence.join(" -> ") }}</p>
    </article>
  </section>
</template>
