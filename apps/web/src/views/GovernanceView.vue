<script setup lang="ts">
import { onMounted, ref } from "vue";

import { api, type OverviewSnapshot } from "../services/api";

const snapshot = ref<OverviewSnapshot | null>(null);
const note = ref("Promote current benchmark-backed canonical graph.");
const orbitId = ref<string>("");

async function refresh() {
  snapshot.value = await api.overview();
}

async function promote() {
  if (!snapshot.value) return;
  await api.promote(snapshot.value.dataset.id, orbitId.value || null, note.value);
  note.value = "Promotion recorded.";
  await refresh();
}

onMounted(refresh);
</script>

<template>
  <section class="page" v-if="snapshot">
    <article class="hero-card">
      <span class="section-label">Promotion And Governance</span>
      <h2 class="hero-title">Approve canonical graph versions with rollback pointers</h2>
      <p class="page-copy">
        Promotions are now explicit runtime records, so we can track why a graph family or dataset view was approved and what run to roll back to.
      </p>
      <div class="input-row">
        <select v-model="orbitId">
          <option value="">Dataset scope</option>
          <option v-for="orbit in snapshot.orbit_classes" :key="orbit.id" :value="orbit.id">
            {{ orbit.id }}
          </option>
        </select>
        <input v-model="note" placeholder="Approval note" />
        <button type="button" @click="promote">Create Promotion</button>
      </div>
    </article>

    <article class="table-card">
      <span class="table-caption">Promotion Records</span>
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Scope</th>
            <th>Note</th>
            <th>Rollback</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="promotion in snapshot.promotions" :key="promotion.id">
            <td>{{ promotion.id }}</td>
            <td>{{ promotion.orbit_id ?? "dataset" }}</td>
            <td>{{ promotion.note }}</td>
            <td>{{ promotion.rollback_target ?? "n/a" }}</td>
          </tr>
        </tbody>
      </table>
    </article>
  </section>
</template>
