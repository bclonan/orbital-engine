from __future__ import annotations

import json
from pathlib import Path

from orbit_contracts import DatasetPayload, OverviewSnapshot, RunReceipt

from orbit_api.domain.ports import ArtifactStore, DatasetRepository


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

