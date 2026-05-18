<script setup lang="ts">
import { computed, onMounted, ref } from "vue";

import MetricCard from "../components/MetricCard.vue";
import {
  api,
  type PaperPortfolio,
  type PluginDescriptor,
  type TerminalAsset,
  type TerminalOverview,
} from "../services/api";

const marketPlugins = ref<PluginDescriptor[]>([]);
const executionPlugins = ref<PluginDescriptor[]>([]);
const terminal = ref<TerminalOverview | null>(null);
const statusMessage = ref("Waiting for terminal snapshot.");
const loading = ref(true);
const error = ref("");

const selectedMarketPlugin = ref("coinbase-public");
const selectedExecutionPlugin = ref("paper-broker");
const selectedTimeframe = ref("1h");
const limit = ref(48);
const symbolsText = ref("BTC-USD,ETH-USD,SOL-USD");

const orderSymbol = ref("BTC-USD");
const orderSide = ref<"buy" | "sell">("buy");
const orderQuantity = ref(0.1);
const orderNotes = ref("");

const marketPlugin = computed(() =>
  marketPlugins.value.find((plugin) => plugin.id === selectedMarketPlugin.value) ?? marketPlugins.value[0],
);

const topAsset = computed<TerminalAsset | null>(() => terminal.value?.assets[0] ?? null);
const portfolio = computed<PaperPortfolio | null>(() => terminal.value?.portfolio ?? null);

function parseSymbols() {
  return symbolsText.value
    .split(",")
    .map((value) => value.trim())
    .filter(Boolean);
}

function trendLine(asset: TerminalAsset) {
  const closes = asset.bars.map((bar) => bar.close);
  if (closes.length <= 4) {
    return closes.map((value) => value.toFixed(2)).join(" -> ");
  }
  const sampled = [
    closes[0],
    closes[Math.floor(closes.length / 3)],
    closes[Math.floor((closes.length * 2) / 3)],
    closes[closes.length - 1],
  ];
  return sampled.map((value) => value?.toFixed(2) ?? "0.00").join(" -> ");
}

async function bootstrap() {
  loading.value = true;
  error.value = "";
  try {
    const [market, execution] = await Promise.all([api.plugins("market_data"), api.plugins("execution")]);
    marketPlugins.value = market;
    executionPlugins.value = execution;
    if (!market.some((plugin) => plugin.id === selectedMarketPlugin.value) && market[0]) {
      selectedMarketPlugin.value = market[0].id;
    }
    if (!execution.some((plugin) => plugin.id === selectedExecutionPlugin.value) && execution[0]) {
      selectedExecutionPlugin.value = execution[0].id;
    }
    if (marketPlugin.value?.default_symbols.length) {
      symbolsText.value = marketPlugin.value.default_symbols.join(",");
      orderSymbol.value = marketPlugin.value.default_symbols[0];
    }
    await refresh();
  } catch (err) {
    error.value = err instanceof Error ? err.message : "Unable to bootstrap terminal.";
  } finally {
    loading.value = false;
  }
}

async function refresh() {
  error.value = "";
  try {
    terminal.value = await api.terminalOverview({
      market_plugin_id: selectedMarketPlugin.value,
      execution_plugin_id: selectedExecutionPlugin.value,
      symbols: parseSymbols(),
      timeframe: selectedTimeframe.value,
      limit: limit.value,
    });
    if (terminal.value.assets[0]) {
      orderSymbol.value = terminal.value.assets[0].symbol;
    }
    statusMessage.value = `Terminal refreshed from ${selectedMarketPlugin.value} at ${new Date().toLocaleTimeString()}.`;
  } catch (err) {
    error.value = err instanceof Error ? err.message : "Unable to refresh terminal.";
  }
}

async function submitOrder() {
  error.value = "";
  try {
    const result = await api.paperOrder({
      plugin_id: selectedExecutionPlugin.value,
      market_plugin_id: selectedMarketPlugin.value,
      symbol: orderSymbol.value,
      side: orderSide.value,
      quantity: orderQuantity.value,
      timeframe: selectedTimeframe.value,
      notes: orderNotes.value,
    });
    if (terminal.value) {
      terminal.value.portfolio = result.portfolio;
    }
    statusMessage.value = `${result.order.status.toUpperCase()}: ${result.order.side} ${result.order.quantity} ${result.order.symbol} @ ${result.order.price.toFixed(2)}`;
    await refresh();
  } catch (err) {
    error.value = err instanceof Error ? err.message : "Paper order failed.";
  }
}

async function resetPaper() {
  error.value = "";
  try {
    const result = await api.resetPaperPortfolio(selectedExecutionPlugin.value);
    if (terminal.value) {
      terminal.value.portfolio = result;
    }
    statusMessage.value = "Paper portfolio reset to fresh state.";
  } catch (err) {
    error.value = err instanceof Error ? err.message : "Unable to reset paper portfolio.";
  }
}

function syncDefaults() {
  if (marketPlugin.value?.default_symbols.length) {
    symbolsText.value = marketPlugin.value.default_symbols.join(",");
    orderSymbol.value = marketPlugin.value.default_symbols[0];
  }
}

onMounted(bootstrap);
</script>

<template>
  <section class="page terminal-page" v-if="loading">
    <article class="terminal-hero">
      <div>
        <span class="section-label">Operator Terminal</span>
        <h2 class="hero-title">Loading terminal</h2>
        <p class="page-copy">Discovering plugins and fetching the first substrate snapshot.</p>
      </div>
    </article>
  </section>

  <section class="page terminal-page" v-else-if="error && !terminal">
    <article class="terminal-hero">
      <div>
        <span class="section-label">Operator Terminal</span>
        <h2 class="hero-title">Terminal unavailable</h2>
        <p class="page-copy">{{ error }}</p>
      </div>
    </article>
  </section>

  <section class="page terminal-page" v-else-if="terminal">
    <article class="terminal-hero">
      <div>
        <span class="section-label">Operator Terminal</span>
        <h2 class="hero-title">Live Feed, Substrate, and Paper Execution</h2>
        <p class="page-copy">
          Real market inputs come through pluggable providers, then get condensed into orbit states, cycle memory, and
          actionable paper-trading cues.
        </p>
      </div>
      <div class="terminal-status">
        <span class="terminal-pill">{{ selectedMarketPlugin }}</span>
        <span class="terminal-pill subtle">{{ selectedExecutionPlugin }}</span>
        <p class="page-copy">{{ statusMessage }}</p>
        <p class="page-copy" v-if="error">{{ error }}</p>
      </div>
    </article>

    <article class="workspace-card">
      <div class="workspace-grid">
        <label class="field-block">
          <span class="table-caption">Market Plugin</span>
          <select v-model="selectedMarketPlugin" @change="syncDefaults">
            <option v-for="plugin in marketPlugins" :key="plugin.id" :value="plugin.id">{{ plugin.name }}</option>
          </select>
        </label>
        <label class="field-block">
          <span class="table-caption">Execution Plugin</span>
          <select v-model="selectedExecutionPlugin">
            <option v-for="plugin in executionPlugins" :key="plugin.id" :value="plugin.id">{{ plugin.name }}</option>
          </select>
        </label>
        <label class="field-block">
          <span class="table-caption">Timeframe</span>
          <select v-model="selectedTimeframe">
            <option value="15m">15m</option>
            <option value="1h">1h</option>
            <option value="1d">1d</option>
          </select>
        </label>
        <label class="field-block">
          <span class="table-caption">Bars</span>
          <input v-model.number="limit" type="number" min="8" max="500" />
        </label>
      </div>
      <label class="field-block wide">
        <span class="table-caption">Symbols</span>
        <input v-model="symbolsText" type="text" placeholder="BTC-USD,ETH-USD,SOL-USD" />
      </label>
      <div class="input-row">
        <button type="button" @click="refresh">Refresh Terminal</button>
        <button type="button" class="secondary-button" @click="resetPaper">Reset Paper Portfolio</button>
      </div>
    </article>

    <div class="metric-grid">
      <MetricCard title="Tracked Assets" :value="terminal.assets.length" detail="Symbols currently flowing through the substrate." />
      <MetricCard title="Paper Equity" :value="portfolio?.equity ?? 0" detail="Marked to market using the selected feed." />
      <MetricCard title="Leader Signal" :value="topAsset?.signal ?? 'hold'" detail="Top condensed cue from the current feed." />
      <MetricCard title="Compression" :value="topAsset?.compression_ratio ?? 0" detail="Raw state count divided by prefix-plus-cycle units." />
    </div>

    <div class="terminal-layout">
      <article class="terminal-panel">
        <div class="terminal-panel-header">
          <div>
            <span class="table-caption">Signal Rack</span>
            <h3 class="terminal-heading">Live substrate cards</h3>
          </div>
        </div>
        <div class="asset-grid">
          <article v-for="asset in terminal.assets" :key="asset.symbol" class="asset-card">
            <div class="asset-topline">
              <div>
                <h4>{{ asset.symbol }}</h4>
                <p class="table-note">{{ asset.asset_class }} via {{ asset.venue }}</p>
              </div>
              <div class="asset-price">
                <strong>{{ asset.last_price.toFixed(2) }}</strong>
                <span :class="asset.price_change >= 0 ? 'positive' : 'negative'">
                  {{ asset.price_change >= 0 ? "+" : "" }}{{ asset.price_change.toFixed(2) }}
                  ({{ (asset.price_change_pct * 100).toFixed(2) }}%)
                </span>
              </div>
            </div>
            <div class="asset-chip-row">
              <span class="terminal-pill">{{ asset.regime_label }}</span>
              <span class="terminal-pill subtle">phase {{ asset.phase }}</span>
              <span class="terminal-pill subtle">{{ asset.signal }}</span>
            </div>
            <p class="page-copy">
              Cycle {{ asset.cycle.join(" > ") }} | next band {{ asset.next_return_band }} | anomaly {{ asset.anomaly_score.toFixed(3) }}
            </p>
            <p class="table-note mono">{{ trendLine(asset) }}</p>
            <p class="table-note" v-for="line in asset.rationale" :key="line">{{ line }}</p>
          </article>
        </div>
      </article>

      <article class="terminal-panel">
        <span class="table-caption">Execution Ticket</span>
        <h3 class="terminal-heading">Paper broker order entry</h3>
        <div class="workspace-grid compact">
          <label class="field-block">
            <span class="table-caption">Symbol</span>
            <select v-model="orderSymbol">
              <option v-for="asset in terminal.assets" :key="asset.symbol" :value="asset.symbol">{{ asset.symbol }}</option>
            </select>
          </label>
          <label class="field-block">
            <span class="table-caption">Side</span>
            <select v-model="orderSide">
              <option value="buy">Buy</option>
              <option value="sell">Sell</option>
            </select>
          </label>
          <label class="field-block">
            <span class="table-caption">Quantity</span>
            <input v-model.number="orderQuantity" type="number" min="0.0001" step="0.0001" />
          </label>
        </div>
        <label class="field-block wide">
          <span class="table-caption">Operator Note</span>
          <input v-model="orderNotes" type="text" placeholder="Optional execution note" />
        </label>
        <div class="input-row">
          <button type="button" @click="submitOrder">Send Paper Order</button>
        </div>
        <div class="portfolio-strip" v-if="portfolio">
          <div>
            <span class="table-caption">Cash</span>
            <strong>{{ portfolio.cash.toFixed(2) }}</strong>
          </div>
          <div>
            <span class="table-caption">Equity</span>
            <strong>{{ portfolio.equity.toFixed(2) }}</strong>
          </div>
          <div>
            <span class="table-caption">Realized PnL</span>
            <strong>{{ portfolio.realized_pnl.toFixed(2) }}</strong>
          </div>
        </div>
      </article>
    </div>

    <div class="terminal-layout">
      <article class="terminal-panel">
        <span class="table-caption">Portfolio</span>
        <h3 class="terminal-heading">Open positions</h3>
        <table>
          <thead>
            <tr>
              <th>Symbol</th>
              <th>Qty</th>
              <th>Avg</th>
              <th>Mkt</th>
              <th>PnL</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="position in portfolio?.positions ?? []" :key="position.symbol">
              <td>{{ position.symbol }}</td>
              <td>{{ position.quantity.toFixed(4) }}</td>
              <td>{{ position.avg_price.toFixed(2) }}</td>
              <td>{{ position.market_price.toFixed(2) }}</td>
              <td :class="position.unrealized_pnl >= 0 ? 'positive' : 'negative'">{{ position.unrealized_pnl.toFixed(2) }}</td>
            </tr>
          </tbody>
        </table>
      </article>

      <article class="terminal-panel">
        <span class="table-caption">Blotter</span>
        <h3 class="terminal-heading">Recent orders</h3>
        <table>
          <thead>
            <tr>
              <th>Time</th>
              <th>Symbol</th>
              <th>Side</th>
              <th>Qty</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="order in portfolio?.orders ?? []" :key="order.id">
              <td>{{ new Date(order.submitted_at).toLocaleTimeString() }}</td>
              <td>{{ order.symbol }}</td>
              <td>{{ order.side }}</td>
              <td>{{ order.quantity.toFixed(4) }}</td>
              <td>{{ order.status }}</td>
            </tr>
          </tbody>
        </table>
      </article>
    </div>

    <div class="terminal-layout">
      <article class="terminal-panel">
        <span class="table-caption">Plugin Health</span>
        <h3 class="terminal-heading">Feed and execution adapters</h3>
        <div class="plugin-grid">
          <div v-for="plugin in terminal.plugins" :key="plugin.plugin_id" class="plugin-health-card">
            <div class="asset-topline">
              <strong>{{ plugin.plugin_id }}</strong>
              <span class="terminal-pill" :class="plugin.status === 'healthy' ? 'success-pill' : 'warning-pill'">{{ plugin.status }}</span>
            </div>
            <p class="table-note">{{ plugin.detail }}</p>
            <p class="table-note">{{ plugin.configured ? "Configured" : "Needs configuration or has limited access" }}</p>
          </div>
        </div>
      </article>

      <article class="terminal-panel">
        <span class="table-caption">Substrate Notes</span>
        <h3 class="terminal-heading">Why this behaves like a tool</h3>
        <p class="page-copy" v-for="line in terminal.substrate_notes" :key="line">{{ line }}</p>
      </article>
    </div>
  </section>
</template>
