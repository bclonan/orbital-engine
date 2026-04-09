<script setup lang="ts">
import { RouterLink, RouterView, useRoute } from "vue-router";

const route = useRoute();

const navItems = [
  { label: "Overview", to: "/" },
  { label: "Terminal", to: "/terminal" },
  { label: "Markets", to: "/markets" },
  { label: "Plugins", to: "/plugins" },
  { label: "Datasets", to: "/datasets" },
  { label: "Orbits", to: "/orbits" },
  { label: "Planner", to: "/planner" },
  { label: "Retrieval Lab", to: "/retrieval" },
  { label: "Benchmarks", to: "/benchmarks" },
  { label: "Backtests", to: "/backtests" },
  { label: "Risk", to: "/risk" },
  { label: "Governance", to: "/governance" },
];
</script>

<template>
  <div class="shell">
    <aside class="sidebar">
      <div class="brand-block">
        <p class="eyebrow">Geometric Memory Runtime</p>
        <h1>Orbit-AI Engine</h1>
        <p class="brand-copy">
          Live feeds, orbit substrate compression, paper execution, and exact replay contracts.
        </p>
      </div>

      <nav class="nav">
        <RouterLink
          v-for="item in navItems"
          :key="item.to"
          :to="item.to"
          class="nav-link"
          :class="{ active: route.path === item.to }"
        >
          {{ item.label }}
        </RouterLink>
      </nav>

      <div class="sidebar-card">
        <span class="sidebar-label">Operator Promise</span>
        <p>Do not memorize the tape. Condense it into orbit, feeder, phase, and exception.</p>
      </div>
    </aside>

    <main class="content">
      <RouterView />
    </main>
  </div>
</template>
