from __future__ import annotations

from hashlib import sha256

from orbit_contracts import ReconstructionContract, SequenceRow

from .modmath import factorize_rows, vector_matrix_multiply


def build_reconstruction_contract(rows: list[SequenceRow], prime: int = 19) -> ReconstructionContract:
    matrix = [[value % prime for value in row.sequence] for row in rows]
    basis_indices, basis_rows, coefficients = factorize_rows(matrix, prime)
    basis_row_ids = [rows[index].id for index in basis_indices]
    checksums: dict[str, str] = {}
    coefficient_map: dict[str, list[int]] = {}
    for row, coefficient_vector in zip(rows, coefficients):
        rebuilt = vector_matrix_multiply(coefficient_vector, basis_rows, prime)
        checksum = sha256(",".join(str(value) for value in rebuilt).encode("utf-8")).hexdigest()
        checksums[row.id] = checksum
        coefficient_map[row.id] = coefficient_vector
    coverage = round(len(coefficient_map) / len(rows), 3) if rows else 1.0
    return ReconstructionContract(
        prime=prime,
        rank=len(basis_rows),
        basis_row_ids=basis_row_ids,
        basis_rows=basis_rows,
        coefficients=coefficient_map,
        checksums=checksums,
        coverage=coverage,
    )
