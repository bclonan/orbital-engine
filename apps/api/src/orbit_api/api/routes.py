from __future__ import annotations

from fastapi import APIRouter, HTTPException

from orbit_contracts import DatasetPayload, PlannerScoreRequest, PromotionRequest, RetrievalQuery

from orbit_api.main import runtime

router = APIRouter()
DEFAULT_DATASET = "reference-orbit-sequences"


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/overview")
def overview(dataset_id: str = DEFAULT_DATASET):
    return runtime.overview(dataset_id)


@router.get("/datasets")
def list_datasets():
    return runtime.list_datasets()


@router.get("/datasets/{dataset_id}")
def get_dataset(dataset_id: str):
    return runtime.get_dataset(dataset_id)


@router.post("/datasets/import")
def import_dataset(payload: DatasetPayload):
    return runtime.import_dataset(payload)


@router.post("/runs/extract")
def run_extract(dataset_id: str = DEFAULT_DATASET):
    return runtime.extract(dataset_id)


@router.get("/orbits")
def get_orbits(dataset_id: str = DEFAULT_DATASET):
    return runtime.get_orbits(dataset_id)


@router.get("/rows/{row_id}")
def get_row(row_id: str, dataset_id: str = DEFAULT_DATASET):
    try:
        return runtime.get_row(dataset_id, row_id)
    except StopIteration as exc:
        raise HTTPException(status_code=404, detail="Row not found") from exc


@router.post("/retrieval/query")
def retrieval_query(query: RetrievalQuery, dataset_id: str = DEFAULT_DATASET):
    return runtime.retrieve(dataset_id, query)


@router.post("/benchmarks/run")
def run_benchmarks(dataset_id: str = DEFAULT_DATASET):
    return runtime.benchmark(dataset_id)


@router.post("/planner/score")
def planner_score(request: PlannerScoreRequest, dataset_id: str = DEFAULT_DATASET):
    try:
        return runtime.planner_score(dataset_id, request)
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/promotions")
def list_promotions(dataset_id: str | None = DEFAULT_DATASET):
    return runtime.list_promotions(dataset_id)


@router.post("/promotions")
def promote(request: PromotionRequest):
    return runtime.promote(request)


@router.get("/runs/{artifact_name}/artifacts")
def get_artifact(artifact_name: str):
    return runtime.artifact(artifact_name)
