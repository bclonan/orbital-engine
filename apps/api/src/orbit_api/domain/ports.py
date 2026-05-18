from __future__ import annotations

from typing import Any, Protocol

from orbit_contracts import DatasetPayload, OverviewSnapshot, PromotionRecord, PromotionRequest, RunReceipt


class DatasetRepository(Protocol):
    def list_datasets(self) -> list[str]:
        ...

    def load(self, dataset_id: str) -> DatasetPayload:
        ...

    def save(self, dataset: DatasetPayload) -> None:
        ...


class ArtifactStore(Protocol):
    def write_receipt(self, receipt: RunReceipt, snapshot: OverviewSnapshot | None = None) -> str:
        ...

    def write_payload(self, prefix: str, payload: Any) -> str:
        ...

    def read(self, artifact_name: str) -> dict:
        ...


class PromotionRepository(Protocol):
    def list(self, dataset_id: str | None = None) -> list[PromotionRecord]:
        ...

    def create(self, request: PromotionRequest, rollback_target: str | None = None) -> PromotionRecord:
        ...
