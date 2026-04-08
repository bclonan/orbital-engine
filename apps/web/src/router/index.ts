import { createRouter, createWebHistory } from "vue-router";

import BenchmarksView from "../views/BenchmarksView.vue";
import DashboardView from "../views/DashboardView.vue";
import DatasetsView from "../views/DatasetsView.vue";
import OrbitsView from "../views/OrbitsView.vue";
import RetrievalView from "../views/RetrievalView.vue";
import RowDetailView from "../views/RowDetailView.vue";

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: "/", component: DashboardView },
    { path: "/datasets", component: DatasetsView },
    { path: "/orbits", component: OrbitsView },
    { path: "/rows/:id", component: RowDetailView, props: true },
    { path: "/retrieval", component: RetrievalView },
    { path: "/benchmarks", component: BenchmarksView },
  ],
});

export default router;

