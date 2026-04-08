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
      <h2 class="hero-title">Vector-only vs orbit-aware retrieval</h2>
      <p class="page-copy">
        Structural bonuses reward period, sink class, explicit orbit hints, and phase alignment.
      </p>
      <div class="input-row">
        <input v-model="query" placeholder="Try: find 3 cycle rows" />
        <button type="button" @click="runQuery">{{ loading ? "Running..." : "Run Query" }}</button>
      </div>
    </article>

    <div class="split" v-if="result">
      <article class="table-card">
        <span class="table-caption">Vector Only</span>
        <table>
          <thead>
            <tr>
              <th>Row</th>
              <th>Score</th>
              <th>Reason</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="hit in result.vector_hits" :key="hit.row_id">
              <td>{{ hit.label }}</td>
              <td>{{ hit.score }}</td>
              <td>{{ hit.reason }}</td>
            </tr>
          </tbody>
        </table>
      </article>

      <article class="table-card">
        <span class="table-caption">Hybrid Orbit Retrieval</span>
        <table>
          <thead>
            <tr>
              <th>Row</th>
              <th>Score</th>
              <th>Reason</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="hit in result.hybrid_hits" :key="hit.row_id">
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

