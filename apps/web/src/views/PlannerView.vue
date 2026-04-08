<script setup lang="ts">
import { onMounted, ref } from "vue";

import { api, type OverviewSnapshot, type PlannerScoreResponse } from "../services/api";

const snapshot = ref<OverviewSnapshot | null>(null);
const selectedRowId = ref("row-01");
const result = ref<PlannerScoreResponse | null>(null);

async function runPlanner() {
  result.value = await api.planner(selectedRowId.value);
}

onMounted(async () => {
  snapshot.value = await api.overview();
  await runPlanner();
});
</script>

<template>
  <section class="page" v-if="snapshot">
    <article class="hero-card">
      <span class="section-label">Planner-State Scorer</span>
      <h2 class="hero-title">Next-state prediction over canonical orbits</h2>
      <p class="page-copy">
        This is the new online planning layer from the v2 spec: branch scoring and sink risk come from orbit family, current phase, and anomaly context.
      </p>
      <div class="input-row">
        <select v-model="selectedRowId">
          <option v-for="row in snapshot.row_specs" :key="row.row_id" :value="row.row_id">
            {{ row.label }}
          </option>
        </select>
        <button type="button" @click="runPlanner">Score Plan</button>
      </div>
    </article>

    <div class="split" v-if="result">
      <article class="panel">
        <span class="section-label">State</span>
        <h3 class="section-title">{{ result.orbit_id }}</h3>
        <p class="page-copy">Sink risk: {{ result.sink_risk }}</p>
        <p class="page-copy">Anomaly score: {{ result.anomaly_score }}</p>
      </article>

      <article class="table-card">
        <span class="table-caption">Candidates</span>
        <table>
          <thead>
            <tr>
              <th>Next state</th>
              <th>Score</th>
              <th>Reason</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="candidate in result.candidates" :key="candidate.next_state">
              <td>{{ candidate.next_state }}</td>
              <td>{{ candidate.score }}</td>
              <td>{{ candidate.reason }}</td>
            </tr>
          </tbody>
        </table>
      </article>
    </div>

    <article class="panel" v-if="result">
      <span class="section-label">Reasoning</span>
      <p class="page-copy" v-for="line in result.reasoning" :key="line">{{ line }}</p>
    </article>
  </section>
</template>
