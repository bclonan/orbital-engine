from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from orbit_ai import compare_retrieval, run_benchmark, score_plan, score_row_spec
from orbit_contracts import (
    DatasetPayload,
    OverviewSnapshot,
    PlannerScoreRequest,
    PlannerScoreResponse,
    PromotionRecord,
    PromotionRequest,
    RetrievalComparison,
    RetrievalQuery,
    RunReceipt,
    SequenceRow,
)
from orbit_engine import build_orbit_index, build_reconstruction_contract
from orbit_engine.extractor import extract_row_spec

from orbit_api.domain.ports import ArtifactStore, DatasetRepository, PromotionRepository


class OrbitRuntime:
    def __init__(self, repository: DatasetRepository, artifacts: ArtifactStore, promotions: PromotionRepository) -> None:
        self.repository = repository
        self.artifacts = artifacts
        self.promotions = promotions
        self.snapshots: dict[str, OverviewSnapshot] = {}
        self.recent_runs: dict[str, list[RunReceipt]] = {}
        for dataset_id in self.repository.list_datasets():
            self.extract(dataset_id, persist=False)

    def list_datasets(self) -> list[dict[str, str]]:
        return [{"id": dataset_id} for dataset_id in self.repository.list_datasets()]

    def import_dataset(self, dataset: DatasetPayload) -> OverviewSnapshot:
        self.repository.save(dataset)
        return self.extract(dataset.dataset.id)

    def extract(self, dataset_id: str, persist: bool = True) -> OverviewSnapshot:
        dataset = self.repository.load(dataset_id)
        orbit_classes, row_specs = build_orbit_index(dataset.rows)
        for row_spec in row_specs:
            score, reason = score_row_spec(row_spec, orbit_classes, row_specs)
            row_spec.anomaly_score = score
            row_spec.anomaly_reason = reason
        reconstruction = build_reconstruction_contract(dataset.rows, dataset.dataset.field)
        receipt = self._make_receipt("extraction", dataset_id, "Canonical orbits and reconstruction contract refreshed.")
        snapshot = OverviewSnapshot(
            dataset=dataset.dataset,
            orbit_classes=orbit_classes,
            row_specs=row_specs,
            reconstruction=reconstruction,
            recent_runs=[receipt],
            benchmark=None,
            promotions=self.promotions.list(dataset_id),
        )
        snapshot.benchmark = run_benchmark(dataset, orbit_classes, row_specs, reconstruction, receipt.id)
        self.snapshots[dataset_id] = snapshot
        self.recent_runs.setdefault(dataset_id, []).insert(0, receipt)
        if persist:
            artifact_name = self.artifacts.write_receipt(receipt, snapshot)
            receipt.artifact_path = artifact_name
        snapshot.recent_runs = self.recent_runs[dataset_id][:10]
        return snapshot

    def overview(self, dataset_id: str) -> OverviewSnapshot:
        if dataset_id not in self.snapshots:
            return self.extract(dataset_id)
        snapshot = self.snapshots[dataset_id]
        snapshot.recent_runs = self.recent_runs.get(dataset_id, [])[:10]
        snapshot.promotions = self.promotions.list(dataset_id)
        return snapshot

    def get_dataset(self, dataset_id: str) -> DatasetPayload:
        return self.repository.load(dataset_id)

    def get_orbits(self, dataset_id: str):
        return self.overview(dataset_id).orbit_classes

    def get_row(self, dataset_id: str, row_id: str):
        snapshot = self.overview(dataset_id)
        return next(row for row in snapshot.row_specs if row.row_id == row_id)

    def retrieve(self, dataset_id: str, query: RetrievalQuery) -> RetrievalComparison:
        snapshot = self.overview(dataset_id)
        receipt = self._make_receipt("retrieval", dataset_id, f"Hybrid retrieval executed for query '{query.text}'.")
        artifact_name = self.artifacts.write_receipt(receipt)
        receipt.artifact_path = artifact_name
        self.recent_runs.setdefault(dataset_id, []).insert(0, receipt)
        return compare_retrieval(snapshot.row_specs, query)

    def planner_score(self, dataset_id: str, request: PlannerScoreRequest) -> PlannerScoreResponse:
        snapshot = self.overview(dataset_id)
        row_spec_map = {row.row_id: row for row in snapshot.row_specs}
        if request.row_id:
            row_spec = row_spec_map[request.row_id]
        elif request.sequence:
            row_spec = extract_row_spec(
                SequenceRow(
                    id="ad-hoc-row",
                    label=request.label,
                    sequence=request.sequence,
                )
            )
            row_spec.anomaly_score = 0.25
            row_spec.anomaly_reason = "ad-hoc sequence scored outside dataset history"
        else:
            raise ValueError("Planner score requires either row_id or sequence.")
        response = score_plan(row_spec, request)
        receipt = self._make_receipt("planner", dataset_id, f"Planner scored next states for '{response.row_id}'.")
        artifact_name = self.artifacts.write_receipt(receipt, snapshot)
        receipt.artifact_path = artifact_name
        self.recent_runs.setdefault(dataset_id, []).insert(0, receipt)
        return response

    def benchmark(self, dataset_id: str):
        dataset = self.repository.load(dataset_id)
        snapshot = self.overview(dataset_id)
        receipt = self._make_receipt("benchmark", dataset_id, "Benchmark suite completed.")
        report = run_benchmark(dataset, snapshot.orbit_classes, snapshot.row_specs, snapshot.reconstruction, receipt.id)
        artifact_name = self.artifacts.write_receipt(receipt)
        receipt.artifact_path = artifact_name
        self.recent_runs.setdefault(dataset_id, []).insert(0, receipt)
        snapshot.benchmark = report
        snapshot.recent_runs = self.recent_runs[dataset_id][:10]
        return report

    def artifact(self, artifact_name: str) -> dict:
        return self.artifacts.read(artifact_name)

    def list_promotions(self, dataset_id: str | None = None) -> list[PromotionRecord]:
        return self.promotions.list(dataset_id)

    def promote(self, request: PromotionRequest) -> PromotionRecord:
        latest = self.recent_runs.get(request.dataset_id, [])
        rollback_target = latest[0].id if latest else None
        record = self.promotions.create(request, rollback_target=rollback_target)
        if request.dataset_id in self.snapshots:
            self.snapshots[request.dataset_id].promotions = self.promotions.list(request.dataset_id)
        receipt = self._make_receipt("promotion", request.dataset_id, f"Promotion approved for {request.orbit_id or 'dataset scope'}.")
        receipt.details = {"promotion_id": record.id, "rollback_target": rollback_target}
        artifact_name = self.artifacts.write_receipt(receipt)
        receipt.artifact_path = artifact_name
        self.recent_runs.setdefault(request.dataset_id, []).insert(0, receipt)
        return record

    def _make_receipt(self, kind: str, dataset_id: str, summary: str) -> RunReceipt:
        return RunReceipt(
            id=f"run-{uuid4().hex[:12]}",
            kind=kind,
            status="completed",
            dataset_id=dataset_id,
            created_at=datetime.now(timezone.utc),
            summary=summary,
            details={"config_version": "v2"},
        )


def build_runtime(base_path: Path) -> OrbitRuntime:
    from orbit_api.adapters.filesystem import JsonArtifactStore, JsonDatasetRepository, JsonPromotionRepository

    repository = JsonDatasetRepository(base_path / "data" / "seed")
    artifacts = JsonArtifactStore(base_path / "data" / "artifacts")
    promotions = JsonPromotionRepository(base_path / "data" / "artifacts" / "promotions.json")
    return OrbitRuntime(repository, artifacts, promotions)
