<script setup lang="ts">
import { onMounted, ref } from "vue";

import MetricCard from "../components/MetricCard.vue";
import { api, type MarketOverview, type RiskState } from "../services/api";

const overview = ref<MarketOverview | null>(null);
const risk = ref<RiskState | null>(null);

onMounted(async () => {
  overview.value = await api.marketOverview();
  risk.value = await api.riskState();
});
</script>

<template>
  <section class="page" v-if="overview && risk">
    <article class="hero-card">
      <span class="section-label">Portfolio And Risk</span>
      <h2 class="hero-title">Risk cockpit and execution guardrails</h2>
      <p class="page-copy">
        Orbit confidence must never directly place capital without a risk layer. This view shows the current exposure envelope and whether kill-switch conditions are present.
      </p>
    </article>

    <div class="metric-grid">
      <MetricCard title="Gross Exposure" :value="risk.gross_exposure" detail="Blueprint proxy gross exposure." />
      <MetricCard title="Net Exposure" :value="risk.net_exposure" detail="Directional net exposure after risk overlay." />
      <MetricCard title="Drawdown" :value="risk.drawdown" detail="Current drawdown proxy." tone="warm" />
      <MetricCard title="Concentration" :value="risk.concentration" detail="Strategy concentration proxy." tone="warm" />
    </div>

    <article class="panel">
      <span class="section-label">Kill Switch</span>
      <h3 class="section-title">{{ risk.kill_switch_armed ? "Armed" : "Clear" }}</h3>
      <p class="page-copy" v-for="note in risk.notes" :key="note">{{ note }}</p>
    </article>

    <article class="table-card">
      <span class="table-caption">Active Universe Risk</span>
      <table>
        <thead>
          <tr>
            <th>Symbol</th>
            <th>Asset</th>
            <th>Liquidity</th>
            <th>Anomaly</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in overview.universe" :key="item.symbol">
            <td>{{ item.symbol }}</td>
            <td>{{ item.asset_class }}</td>
            <td>{{ item.liquidity_bucket }}</td>
            <td>{{ item.anomaly_score }}</td>
          </tr>
        </tbody>
      </table>
    </article>
  </section>
</template>
