<script setup lang="ts">
import { onMounted, ref } from "vue";

import MetricCard from "../components/MetricCard.vue";
import { api, type MarketOverview } from "../services/api";

const overview = ref<MarketOverview | null>(null);
const statusMessage = ref("Idle");

async function refresh() {
  overview.value = await api.marketOverview();
}

async function runIngest() {
  if (!overview.value) return;
  const symbols = overview.value.universe.slice(0, 3).map((item) => item.symbol);
  const result = await api.ingestJob(overview.value.dataset.id, "polygon+ccxt", symbols);
  statusMessage.value = `${result.status}: ${result.detail}`;
  await refresh();
}

async function runBackfill() {
  if (!overview.value) return;
  const symbols = overview.value.universe.slice(0, 3).map((item) => item.symbol);
  const result = await api.featureBackfill(overview.value.dataset.id, symbols, ["1h", "1d"]);
  statusMessage.value = `${result.features_generated} feature windows generated`;
}

async function runMemoryExtract() {
  if (!overview.value) return;
  const symbols = overview.value.universe.slice(0, 3).map((item) => item.symbol);
  const result = await api.memoryExtract(overview.value.dataset.id, symbols, "1h");
  statusMessage.value = `${result.orbit_count} orbits refreshed at ${result.horizon}`;
  await refresh();
}

onMounted(refresh);
</script>

<template>
  <section class="page" v-if="overview">
    <article class="hero-card">
      <span class="section-label">Research Workbench</span>
      <h2 class="hero-title">{{ overview.dataset.name }}</h2>
      <p class="page-copy">
        Market-profile operator surface for connector health, universe selection, feature backfill, orbit memory extraction, and current signal state.
      </p>
      <div class="input-row">
        <button type="button" @click="runIngest">Run Ingest</button>
        <button type="button" @click="runBackfill">Backfill Features</button>
        <button type="button" @click="runMemoryExtract">Refresh Memory</button>
      </div>
      <p class="page-copy">{{ statusMessage }}</p>
    </article>

    <div class="metric-grid">
      <MetricCard title="Universe Size" :value="overview.universe.length" detail="Tracked symbols in the current markets profile." />
      <MetricCard title="Latest Signal" :value="overview.latest_signal.signal" detail="Current orbit-aware regime output." />
      <MetricCard title="Backtest Return" :value="overview.latest_backtest.total_return" detail="Most recent deterministic proxy backtest result." />
      <MetricCard title="Kill Switch" :value="overview.risk.kill_switch_armed ? 'Armed' : 'Clear'" detail="Portfolio safety state derived from orbit risk pressure." tone="warm" />
    </div>

    <div class="split">
      <article class="table-card">
        <span class="table-caption">Connector Health</span>
        <table>
          <thead>
            <tr>
              <th>Connector</th>
              <th>Status</th>
              <th>Detail</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="connector in overview.connectors" :key="connector.connector">
              <td>{{ connector.connector }}</td>
              <td>{{ connector.status }}</td>
              <td>{{ connector.detail }}</td>
            </tr>
          </tbody>
        </table>
      </article>

      <article class="table-card">
        <span class="table-caption">Universe Builder</span>
        <table>
          <thead>
            <tr>
              <th>Symbol</th>
              <th>Venue</th>
              <th>Orbit</th>
              <th>Phase</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in overview.universe" :key="item.symbol">
              <td>{{ item.symbol }}</td>
              <td>{{ item.venue }}</td>
              <td class="mono">{{ item.active_orbit_id }}</td>
              <td>{{ item.phase }}</td>
            </tr>
          </tbody>
        </table>
      </article>
    </div>

    <article class="panel">
      <span class="section-label">Latest Signal</span>
      <h3 class="section-title">{{ overview.latest_signal.symbol }} · {{ overview.latest_signal.signal }}</h3>
      <p class="page-copy">Confidence: {{ overview.latest_signal.confidence }}</p>
      <p class="page-copy">Risk overlay: {{ overview.latest_signal.risk_overlay }}</p>
      <p class="page-copy" v-for="line in overview.latest_signal.explanation" :key="line">{{ line }}</p>
    </article>
  </section>
</template>

