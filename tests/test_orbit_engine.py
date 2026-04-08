from orbit_contracts import DatasetPayload
from orbit_engine import build_orbit_index, build_reconstruction_contract


def load_dataset() -> DatasetPayload:
    from pathlib import Path

    path = Path(__file__).resolve().parents[1] / "data" / "seed" / "reference-orbit-sequences.json"
    return DatasetPayload.model_validate_json(path.read_text(encoding="utf-8"))


def test_reference_dataset_extracts_expected_orbits():
    dataset = load_dataset()
    orbit_classes, row_specs = build_orbit_index(dataset.rows)
    periods = sorted(orbit.period for orbit in orbit_classes)
    assert periods == [1, 3, 8]
    assert len(row_specs) == dataset.dataset.row_count


def test_reconstruction_contract_rebuilds_rows():
    dataset = load_dataset()
    contract = build_reconstruction_contract(dataset.rows, dataset.dataset.field)
    assert contract.rank >= 3
    assert set(contract.coefficients) == {row.id for row in dataset.rows}

