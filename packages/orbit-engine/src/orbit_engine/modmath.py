from __future__ import annotations

from copy import deepcopy


def mod_inv(value: int, prime: int) -> int:
    value %= prime
    if value == 0:
        raise ZeroDivisionError("Cannot invert zero in a finite field.")
    return pow(value, -1, prime)


def rank_mod(rows: list[list[int]], prime: int) -> int:
    if not rows:
        return 0
    matrix = [row[:] for row in rows]
    row_count = len(matrix)
    column_count = len(matrix[0])
    pivot_row = 0
    for column in range(column_count):
        pivot = None
        for candidate in range(pivot_row, row_count):
            if matrix[candidate][column] % prime != 0:
                pivot = candidate
                break
        if pivot is None:
            continue
        matrix[pivot_row], matrix[pivot] = matrix[pivot], matrix[pivot_row]
        inverse = mod_inv(matrix[pivot_row][column], prime)
        matrix[pivot_row] = [(value * inverse) % prime for value in matrix[pivot_row]]
        for other in range(row_count):
            if other == pivot_row:
                continue
            factor = matrix[other][column] % prime
            if factor == 0:
                continue
            matrix[other] = [
                (value - factor * pivot_value) % prime
                for value, pivot_value in zip(matrix[other], matrix[pivot_row])
            ]
        pivot_row += 1
        if pivot_row == row_count:
            break
    return pivot_row


def invert_matrix(matrix: list[list[int]], prime: int) -> list[list[int]]:
    size = len(matrix)
    augmented = [
        row[:] + [1 if row_index == column_index else 0 for column_index in range(size)]
        for row_index, row in enumerate(deepcopy(matrix))
    ]
    pivot_row = 0
    for column in range(size):
        pivot = None
        for candidate in range(pivot_row, size):
            if augmented[candidate][column] % prime != 0:
                pivot = candidate
                break
        if pivot is None:
            raise ValueError("Matrix is singular and cannot be inverted.")
        augmented[pivot_row], augmented[pivot] = augmented[pivot], augmented[pivot_row]
        inverse = mod_inv(augmented[pivot_row][column], prime)
        augmented[pivot_row] = [(value * inverse) % prime for value in augmented[pivot_row]]
        for other in range(size):
            if other == pivot_row:
                continue
            factor = augmented[other][column] % prime
            if factor == 0:
                continue
            augmented[other] = [
                (value - factor * pivot_value) % prime
                for value, pivot_value in zip(augmented[other], augmented[pivot_row])
            ]
        pivot_row += 1
    return [row[size:] for row in augmented]


def pivot_columns(matrix: list[list[int]], prime: int) -> list[int]:
    working = [row[:] for row in matrix]
    row_count = len(working)
    column_count = len(working[0])
    pivot_row = 0
    pivots: list[int] = []
    for column in range(column_count):
        pivot = None
        for candidate in range(pivot_row, row_count):
            if working[candidate][column] % prime != 0:
                pivot = candidate
                break
        if pivot is None:
            continue
        working[pivot_row], working[pivot] = working[pivot], working[pivot_row]
        inverse = mod_inv(working[pivot_row][column], prime)
        working[pivot_row] = [(value * inverse) % prime for value in working[pivot_row]]
        for other in range(row_count):
            if other == pivot_row:
                continue
            factor = working[other][column] % prime
            if factor == 0:
                continue
            working[other] = [
                (value - factor * pivot_value) % prime
                for value, pivot_value in zip(working[other], working[pivot_row])
            ]
        pivots.append(column)
        pivot_row += 1
        if pivot_row == row_count:
            break
    return pivots


def vector_matrix_multiply(vector: list[int], matrix: list[list[int]], prime: int) -> list[int]:
    columns = list(zip(*matrix))
    return [sum(left * right for left, right in zip(vector, column)) % prime for column in columns]


def select_basis_rows(matrix: list[list[int]], prime: int) -> tuple[list[int], list[list[int]]]:
    basis_indices: list[int] = []
    basis_rows: list[list[int]] = []
    current_rank = 0
    for index, row in enumerate(matrix):
        candidate_rank = rank_mod(basis_rows + [row], prime)
        if candidate_rank > current_rank:
            basis_indices.append(index)
            basis_rows.append(row)
            current_rank = candidate_rank
    return basis_indices, basis_rows


def factorize_rows(matrix: list[list[int]], prime: int) -> tuple[list[int], list[list[int]], list[list[int]]]:
    basis_indices, basis_rows = select_basis_rows(matrix, prime)
    pivots = pivot_columns(basis_rows, prime)
    pivot_matrix = [[row[column] % prime for column in pivots] for row in basis_rows]
    inverse = invert_matrix(pivot_matrix, prime)
    coefficients: list[list[int]] = []
    for row in matrix:
        probe = [row[column] % prime for column in pivots]
        coefficients.append(vector_matrix_multiply(probe, inverse, prime))
    return basis_indices, basis_rows, coefficients

