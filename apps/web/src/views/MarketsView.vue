<script setup lang="ts">
import { onMounted, ref } from "vue";

import MetricCard from "../components/MetricCard.vue";
import { api, type MarketOverview, type PluginDescriptor } from "../services/api";

const overview = ref<MarketOverview | null>(null);
const statusMessage = ref("Idle");
const loading = ref(true);
const error = ref("");
const marketPlugins = ref<PluginDescriptor[]>([]);
const selectedIngestSource = ref("demo-market-data");

function liveDatasetId(datasetId: string) {
  return `${datasetId}-live`;
}

async function refresh() {
  loading.value = true;
  error.value = "";
  try {
    const [marketOverview, plugins] = await Promise.all([api.marketOverview(), api.plugins("market_data")]);
    overview.value = marketOverview;
    marketPlugins.value = plugins;
    if (!plugins.some((plugin) => plugin.id === selectedIngestSource.value) && plugins[0]) {
      selectedIngestSource.value = plugins[0].id;
    }
  } catch (err) {
    error.value = err instanceof Error ? err.message : "Unable to load markets overview.";
  } finally {
    loading.value = false;
  }
}

async function runIngest() {
  if (!overview.value) return;
  const symbols = overview.value.universe.slice(0, 3).map((item) => item.symbol);
  try {
    const result = await api.ingestJob(liveDatasetId(overview.value.dataset.id), selectedIngestSource.value, symbols);
    statusMessage.value = `${result.status}: ${result.detail}`;
    await refresh();
  } catch (err) {
    statusMessage.value = err instanceof Error ? err.message : "Ingest failed.";
  }
}

async function runBackfill() {
  if (!overview.value) return;
  const symbols = overview.value.universe.slice(0, 3).map((item) => item.symbol);
  try {
    const result = await api.featureBackfill(overview.value.dataset.id, symbols, ["1h", "1d"]);
    statusMessage.value = result.detail;
  } catch (err) {
    statusMessage.value = err instanceof Error ? err.message : "Feature backfill failed.";
  }
}

async function runMemoryExtract() {
  if (!overview.value) return;
  const symbols = overview.value.universe.slice(0, 3).map((item) => item.symbol);
  try {
    const result = await api.memoryExtract(overview.value.dataset.id, symbols, "1h");
    statusMessage.value = `${result.orbit_count} orbits refreshed at ${result.horizon}`;
    await refresh();
  } catch (err) {
    statusMessage.value = err instanceof Error ? err.message : "Memory refresh failed.";
  }
}

onMounted(refresh);
</script>

<template>
  <section class="page" v-if="loading">
    <article class="hero-card">
      <span class="section-label">Research Workbench</span>
      <h2 class="hero-title">Loading markets profile</h2>
      <p class="page-copy">Fetching the current market dataset snapshot and available adapters.</p>
    </article>
  </section>

  <section class="page" v-else-if="error">
    <article class="hero-card">
      <span class="section-label">Research Workbench</span>
      <h2 class="hero-title">Markets overview unavailable</h2>
      <p class="page-copy">{{ error }}</p>
    </article>
  </section>

  <section class="page" v-else-if="overview">
    <article class="hero-card">
      <span class="section-label">Research Workbench</span>
      <h2 class="hero-title">{{ overview.dataset.name }}</h2>
      <p class="page-copy">
        Market-profile operator surface for connector health, universe selection, feature backfill, orbit memory extraction, and current signal state.
      </p>
      <label class="field-block">
        <span class="table-caption">Ingest Source Plugin</span>
        <select v-model="selectedIngestSource">
          <option v-for="plugin in marketPlugins" :key="plugin.id" :value="plugin.id">{{ plugin.name }}</option>
        </select>
      </label>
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
      <h3 class="section-title">{{ overview.latest_signal.symbol }} | {{ overview.latest_signal.signal }}</h3>
      <p class="page-copy">Confidence: {{ overview.latest_signal.confidence }}</p>
      <p class="page-copy">Risk overlay: {{ overview.latest_signal.risk_overlay }}</p>
      <p class="page-copy" v-for="line in overview.latest_signal.explanation" :key="line">{{ line }}</p>
    </article>
  </section>
</template>
