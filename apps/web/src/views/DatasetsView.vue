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
  <section class="page" v-if="snapshot">
    <article class="hero-card">
      <span class="section-label">Dataset Workspace</span>
      <h2 class="hero-title">Reference dataset</h2>
      <p class="page-copy">
        The seeded dataset mirrors the supplied proof anchors: one dominant 8-cycle, one 3-cycle,
        and a zero sink, all stored over <span class="mono">F19</span>.
      </p>
      <div class="stats-grid">
        <MetricCard title="Dataset ID" :value="snapshot.dataset.id" detail="Immutable version key for the loaded dataset." />
        <MetricCard title="Rows" :value="snapshot.dataset.row_count" detail="Sequence rows currently indexed in the runtime." />
        <MetricCard title="Columns" :value="snapshot.dataset.column_count" detail="Fixed observation horizon used for replay and benchmarks." />
        <MetricCard title="Field" :value="`F${snapshot.dataset.field}`" detail="Prime field used for exact modular reconstruction." />
      </div>
    </article>

    <article class="table-card">
      <span class="table-caption">Row Specs</span>
      <table>
        <thead>
          <tr>
            <th>Row</th>
            <th>Prefix</th>
            <th>Terminal Orbit</th>
            <th>Phase</th>
            <th>Confidence</th>
            <th>Anomaly</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in snapshot.row_specs" :key="row.row_id">
            <td>
              <RouterLink :to="`/rows/${row.row_id}`">{{ row.label }}</RouterLink>
            </td>
            <td class="mono">{{ row.prefix.join(", ") || "direct orbit" }}</td>
            <td class="mono">{{ row.terminal_component }}</td>
            <td>{{ row.phase_offset }}</td>
            <td>{{ row.confidence }}</td>
            <td>{{ row.anomaly_score }}</td>
          </tr>
        </tbody>
      </table>
    </article>
  </section>
</template>
