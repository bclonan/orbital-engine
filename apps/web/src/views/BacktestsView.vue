<script setup lang="ts">
import { onMounted, ref } from "vue";

import { api, type BacktestRun, type MarketOverview } from "../services/api";

const overview = ref<MarketOverview | null>(null);
const run = ref<BacktestRun | null>(null);

async function refresh() {
  overview.value = await api.marketOverview();
  if (overview.value) {
    run.value = await api.backtestRun(overview.value.dataset.id, "orbit-hybrid-regime", overview.value.universe.slice(0, 3).map((item) => item.symbol));
  }
}

onMounted(refresh);
</script>

<template>
  <section class="page" v-if="overview && run">
    <article class="hero-card">
      <span class="section-label">Backtest Studio</span>
      <h2 class="hero-title">Cost-aware proxy benchmark</h2>
      <p class="page-copy">
        This blueprint surface packages orbit-aware regime signals into a fee and slippage aware backtest summary so the strategy layer is never separated from execution reality.
      </p>
    </article>

    <div class="metric-grid">
      <article class="metric-card">
        <span class="metric-title">Strategy</span>
        <strong class="metric-value">{{ run.strategy }}</strong>
        <p class="metric-detail">Symbols: {{ run.symbols.join(", ") }}</p>
      </article>
      <article class="metric-card">
        <span class="metric-title">Total Return</span>
        <strong class="metric-value">{{ run.total_return }}</strong>
        <p class="metric-detail">Proxy walk-forward return.</p>
      </article>
      <article class="metric-card">
        <span class="metric-title">Sharpe Proxy</span>
        <strong class="metric-value">{{ run.sharpe_proxy }}</strong>
        <p class="metric-detail">Risk-adjusted performance estimate.</p>
      </article>
      <article class="metric-card">
        <span class="metric-title">Max Drawdown</span>
        <strong class="metric-value">{{ run.max_drawdown }}</strong>
        <p class="metric-detail">Execution blueprint risk summary.</p>
      </article>
    </div>

    <article class="panel">
      <span class="section-label">Run Notes</span>
      <p class="page-copy" v-for="note in run.notes" :key="note">{{ note }}</p>
    </article>
  </section>
</template>

