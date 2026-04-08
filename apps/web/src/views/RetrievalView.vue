<script setup lang="ts">
import { ref } from "vue";

import { api, type RetrievalComparison } from "../services/api";

const query = ref("find 8 cycle rows");
const result = ref<RetrievalComparison | null>(null);
const loading = ref(false);

async function runQuery() {
  loading.value = true;
  result.value = await api.retrieval(query.value, 5);
  loading.value = false;
}

runQuery();
</script>

<template>
  <section class="page">
    <article class="hero-card">
      <span class="section-label">AI Retrieval Lab</span>
      <h2 class="hero-title">Baseline families side by side</h2>
      <p class="page-copy">
        The lab now compares vector, graph, memory, and hybrid retrieval channels through one shared benchmark contract.
      </p>
      <div class="input-row">
        <input v-model="query" placeholder="Try: find 3 cycle rows" />
        <button type="button" @click="runQuery">{{ loading ? "Running..." : "Run Query" }}</button>
      </div>
    </article>

    <div class="orbit-grid" v-if="result">
      <article class="table-card" v-for="channel in result.channels" :key="channel.family">
        <span class="table-caption">{{ channel.family }}</span>
        <p class="table-note">Latency {{ channel.latency_ms }} ms</p>
        <p class="table-note" v-for="note in channel.notes" :key="note">{{ note }}</p>
        <table>
          <thead>
            <tr>
              <th>Row</th>
              <th>Score</th>
              <th>Reason</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="hit in channel.hits" :key="`${channel.family}-${hit.row_id}`">
              <td>{{ hit.label }}</td>
              <td>{{ hit.score }}</td>
              <td>{{ hit.reason }}</td>
            </tr>
          </tbody>
        </table>
      </article>
    </div>
  </section>
</template>
