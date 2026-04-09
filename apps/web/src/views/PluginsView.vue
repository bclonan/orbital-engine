<script setup lang="ts">
import { onMounted, ref } from "vue";

import { api, type PluginDescriptor, type PluginHealth } from "../services/api";

const plugins = ref<PluginDescriptor[]>([]);
const health = ref<PluginHealth[]>([]);

onMounted(async () => {
  const [pluginList, healthList] = await Promise.all([api.plugins(), api.pluginHealth()]);
  plugins.value = pluginList;
  health.value = healthList;
});

function statusFor(pluginId: string) {
  return health.value.find((item) => item.plugin_id === pluginId);
}
</script>

<template>
  <section class="page">
    <article class="hero-card">
      <span class="section-label">Plugin Rack</span>
      <h2 class="hero-title">Provider-agnostic adapters</h2>
      <p class="page-copy">
        Real data and execution come in through discoverable plugins under the repo-level <span class="mono">plugins/</span>
        directory, so the runtime stays adapter-agnostic while still becoming a practical application.
      </p>
    </article>

    <div class="plugin-grid">
      <article v-for="plugin in plugins" :key="plugin.id" class="plugin-card">
        <div class="asset-topline">
          <div>
            <span class="table-caption">{{ plugin.kind }}</span>
            <h3 class="terminal-heading">{{ plugin.name }}</h3>
          </div>
          <span class="terminal-pill">{{ statusFor(plugin.id)?.status ?? "unknown" }}</span>
        </div>
        <p class="page-copy">{{ plugin.description }}</p>
        <p class="table-note">Version {{ plugin.version }} | Auth: {{ plugin.auth_mode }}</p>
        <p class="table-note">Default symbols: {{ plugin.default_symbols.join(", ") || "n/a" }}</p>
        <p class="table-note">Capabilities: {{ plugin.capabilities.join(", ") }}</p>
        <p class="table-note">Config fields: {{ plugin.config_fields.join(", ") || "none" }}</p>
        <p class="table-note">{{ statusFor(plugin.id)?.detail }}</p>
      </article>
    </div>
  </section>
</template>
