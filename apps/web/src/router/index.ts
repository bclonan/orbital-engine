import { createRouter, createWebHashHistory } from "vue-router";

import BenchmarksView from "../views/BenchmarksView.vue";
import BacktestsView from "../views/BacktestsView.vue";
import DashboardView from "../views/DashboardView.vue";
import DatasetsView from "../views/DatasetsView.vue";
import GovernanceView from "../views/GovernanceView.vue";
import MarketsView from "../views/MarketsView.vue";
import OrbitsView from "../views/OrbitsView.vue";
import PlannerView from "../views/PlannerView.vue";
import PluginsView from "../views/PluginsView.vue";
import RetrievalView from "../views/RetrievalView.vue";
import RiskView from "../views/RiskView.vue";
import RowDetailView from "../views/RowDetailView.vue";
import TerminalView from "../views/TerminalView.vue";

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: "/", component: DashboardView },
    { path: "/terminal", component: TerminalView },
    { path: "/markets", component: MarketsView },
    { path: "/plugins", component: PluginsView },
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
