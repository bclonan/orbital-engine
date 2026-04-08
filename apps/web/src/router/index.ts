import { createRouter, createWebHistory } from "vue-router";

import BenchmarksView from "../views/BenchmarksView.vue";
import BacktestsView from "../views/BacktestsView.vue";
import DashboardView from "../views/DashboardView.vue";
import DatasetsView from "../views/DatasetsView.vue";
import GovernanceView from "../views/GovernanceView.vue";
import MarketsView from "../views/MarketsView.vue";
import OrbitsView from "../views/OrbitsView.vue";
import PlannerView from "../views/PlannerView.vue";
import RetrievalView from "../views/RetrievalView.vue";
import RiskView from "../views/RiskView.vue";
import RowDetailView from "../views/RowDetailView.vue";

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: "/", component: DashboardView },
    { path: "/markets", component: MarketsView },
    { path: "/datasets", component: DatasetsView },
    { path: "/orbits", component: OrbitsView },
    { path: "/rows/:id", component: RowDetailView, props: true },
    { path: "/planner", component: PlannerView },
    { path: "/retrieval", component: RetrievalView },
    { path: "/benchmarks", component: BenchmarksView },
    { path: "/backtests", component: BacktestsView },
    { path: "/risk", component: RiskView },
    { path: "/governance", component: GovernanceView },
  ],
});

export default router;
