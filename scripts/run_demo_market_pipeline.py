from __future__ import annotations

from pathlib import Path

from orbit_ai import demo_pipeline_output


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    output = demo_pipeline_output(root)
    print(output, end="")
    artifact_dir = root / "data" / "artifacts" / "demo"
    artifact_dir.mkdir(parents=True, exist_ok=True)
    (artifact_dir / "demo_pipeline_output.txt").write_text(output, encoding="utf-8")


if __name__ == "__main__":
    main()
