from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from orbit_contracts import DatasetPayload, OverviewSnapshot, PromotionRecord, PromotionRequest, RunReceipt

from orbit_api.domain.ports import ArtifactStore, DatasetRepository, PromotionRepository


class JsonDatasetRepository(DatasetRepository):
    def __init__(self, base_path: Path) -> None:
        self.base_path = base_path

    def list_datasets(self) -> list[str]:
        return sorted(path.stem for path in self.base_path.glob("*.json"))

    def load(self, dataset_id: str) -> DatasetPayload:
        path = self.base_path / f"{dataset_id}.json"
        return DatasetPayload.model_validate_json(path.read_text(encoding="utf-8"))

    def save(self, dataset: DatasetPayload) -> None:
        path = self.base_path / f"{dataset.dataset.id}.json"
        path.write_text(dataset.model_dump_json(indent=2), encoding="utf-8")


class JsonArtifactStore(ArtifactStore):
    def __init__(self, base_path: Path) -> None:
        self.base_path = base_path
        self.base_path.mkdir(parents=True, exist_ok=True)

    def write_receipt(self, receipt: RunReceipt, snapshot: OverviewSnapshot | None = None) -> str:
        artifact_name = f"{receipt.id}.json"
        payload = {
            "receipt": receipt.model_dump(mode="json"),
            "snapshot": snapshot.model_dump(mode="json") if snapshot else None,
        }
        (self.base_path / artifact_name).write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return artifact_name

    def read(self, artifact_name: str) -> dict:
        path = self.base_path / artifact_name
        return json.loads(path.read_text(encoding="utf-8"))


class JsonPromotionRepository(PromotionRepository):
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.write_text("[]", encoding="utf-8")

    def list(self, dataset_id: str | None = None) -> list[PromotionRecord]:
        entries = json.loads(self.path.read_text(encoding="utf-8"))
        records = [PromotionRecord.model_validate(entry) for entry in entries]
        records.sort(key=lambda item: item.created_at, reverse=True)
        if dataset_id is None:
            return records
        return [record for record in records if record.dataset_id == dataset_id]

    def create(self, request: PromotionRequest, rollback_target: str | None = None) -> PromotionRecord:
        record = PromotionRecord(
            id=f"promotion-{uuid4().hex[:10]}",
            dataset_id=request.dataset_id,
            orbit_id=request.orbit_id,
            status="approved",
            note=request.note,
            approved_by=request.approved_by,
            created_at=datetime.now(timezone.utc),
            rollback_target=rollback_target,
        )
        current = json.loads(self.path.read_text(encoding="utf-8"))
        current.append(record.model_dump(mode="json"))
        self.path.write_text(json.dumps(current, indent=2), encoding="utf-8")
        return record
