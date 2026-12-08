"""Grover's search: find a marked bitstring among N = 2**n in ~sqrt(N) steps.

Each Grover iteration is:
  1. Oracle    - flips the phase of the marked state(s).
  2. Diffuser  - reflects every amplitude about the mean, which boosts the
                 marked state(s) and shrinks the rest.

The best number of iterations for M marked states out of N is about
floor(pi / 4 * sqrt(N / M)). Going past it overshoots and accuracy drops.

Why it matters for finance later: the same "amplitude amplification" trick
powers quantum amplitude estimation, which is the senior-stage option
pricing project.
"""

from __future__ import annotations

import argparse
import math
from collections.abc import Iterable

from qiskit import QuantumCircuit

from qpo.backend import run_counts


def _validate(targets: list[str]) -> int:
    if not targets:
        raise ValueError("need at least one marked bitstring")
    n = len(targets[0])
    for t in targets:
        if len(t) != n or set(t) - {"0", "1"}:
            raise ValueError(f"marked states must be equal-length bitstrings, got {targets}")
    return n


def _mcz(qc: QuantumCircuit, n: int) -> None:
    """Multi-controlled Z on all n qubits (H . MCX . H on the last qubit)."""
    if n == 1:
        qc.z(0)
        return
    qc.h(n - 1)
    qc.mcx(list(range(n - 1)), n - 1)
    qc.h(n - 1)


def oracle(targets: Iterable[str]) -> QuantumCircuit:
    """Phase oracle: |x> -> -|x> for every marked x, identity otherwise.

    Bitstrings are read like Qiskit's measurement output: the leftmost
    character is the highest-index qubit.
    """
    targets = list(targets)
    n = _validate(targets)
    qc = QuantumCircuit(n, name="oracle")
    for t in targets:
        zeros = [q for q, bit in enumerate(reversed(t)) if bit == "0"]
        if zeros:
            qc.x(zeros)
        _mcz(qc, n)
        if zeros:
            qc.x(zeros)
    return qc


def diffuser(n: int) -> QuantumCircuit:
    """Inversion about the mean: 2|s><s| - I, with |s> the uniform state."""
    qc = QuantumCircuit(n, name="diffuser")
    qc.h(range(n))
    qc.x(range(n))
    _mcz(qc, n)
    qc.x(range(n))
    qc.h(range(n))
    return qc


def optimal_iterations(n_qubits: int, n_marked: int = 1) -> int:
    """floor(pi/4 * sqrt(N/M)), and at least 1."""
    ratio = (2**n_qubits) / n_marked
    return max(1, math.floor(math.pi / 4 * math.sqrt(ratio)))


def grover_circuit(targets: Iterable[str], iterations: int | None = None) -> QuantumCircuit:
    """Full Grover search circuit for the given marked bitstrings."""
    targets = list(targets)
    n = _validate(targets)
    k = optimal_iterations(n, len(set(targets))) if iterations is None else iterations

    qc = QuantumCircuit(n, n, name="grover")
    qc.h(range(n))
    orc, diff = oracle(set(targets)), diffuser(n)
    for _ in range(k):
        qc.compose(orc, inplace=True)
        qc.compose(diff, inplace=True)
    qc.measure(range(n), range(n))
    return qc


def success_probability(counts: dict[str, int], targets: Iterable[str]) -> float:
    """Fraction of shots that landed on a marked state."""
    total = sum(counts.values())
    return sum(counts.get(t, 0) for t in set(targets)) / total


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Grover's search on a simulator.")
    parser.add_argument("targets", nargs="+", help="marked bitstring(s), e.g. 101")
    parser.add_argument("--iterations", type=int, default=None)
    parser.add_argument("--shots", type=int, default=2048)
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()

    qc = grover_circuit(args.targets, args.iterations)
    counts = run_counts(qc, shots=args.shots, seed=args.seed)
    top = sorted(counts.items(), key=lambda kv: -kv[1])[:5]
    print(f"Searching {2 ** qc.num_qubits} states for {args.targets}")
    print("Top outcomes:", top)
    print(f"Success probability: {success_probability(counts, args.targets):.3f}")


if __name__ == "__main__":
    main()
