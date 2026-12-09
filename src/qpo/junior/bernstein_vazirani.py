"""Bernstein-Vazirani: recover a hidden bitstring s with ONE query.

The black box computes f(x) = s . x (mod 2). Classically you need n queries
(one per bit of s). The quantum version uses phase kickback:

  1. Put n input qubits in |+> and one ancilla in |->.
  2. Query the oracle once: each CNOT from input i (where s_i = 1) kicks
     a -1 phase back onto that input.
  3. Hadamard the inputs again: the state is now exactly |s>.

It is the cleanest example of a provable quantum speed-up in query count.
"""

from __future__ import annotations

import argparse

from qiskit import QuantumCircuit

from qpo.backend import run_counts


def _validate(secret: str) -> int:
    if not secret or set(secret) - {"0", "1"}:
        raise ValueError(f"secret must be a non-empty bitstring, got {secret!r}")
    return len(secret)


def bv_oracle(secret: str) -> QuantumCircuit:
    """Oracle for f(x) = s . x mod 2 on n inputs plus one ancilla (last qubit)."""
    n = _validate(secret)
    qc = QuantumCircuit(n + 1, name="bv_oracle")
    # leftmost char is the highest-index qubit, matching measurement output
    for q, bit in enumerate(reversed(secret)):
        if bit == "1":
            qc.cx(q, n)
    return qc


def bv_circuit(secret: str) -> QuantumCircuit:
    """Full circuit; measuring the inputs returns the secret exactly."""
    n = _validate(secret)
    qc = QuantumCircuit(n + 1, n, name="bernstein_vazirani")
    qc.x(n)
    qc.h(range(n + 1))
    qc.barrier()
    qc.compose(bv_oracle(secret), inplace=True)
    qc.barrier()
    qc.h(range(n))
    qc.measure(range(n), range(n))
    return qc


def classical_queries(secret: str) -> int:
    """A classical solver asks f(e_i) for each unit vector: n queries."""
    return _validate(secret)


def main() -> None:
    parser = argparse.ArgumentParser(description="Recover a hidden bitstring in one query.")
    parser.add_argument("secret", help="hidden bitstring, e.g. 1011")
    parser.add_argument("--shots", type=int, default=1024)
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()

    qc = bv_circuit(args.secret)
    print(qc.draw(output="text"))
    counts = run_counts(qc, shots=args.shots, seed=args.seed)
    print("Counts:", counts)
    print(f"Quantum queries: 1   Classical queries: {classical_queries(args.secret)}")


if __name__ == "__main__":
    main()
