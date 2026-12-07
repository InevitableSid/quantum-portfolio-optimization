"""Bell states: the simplest demonstration of entanglement.

The circuit H(0) then CNOT(0 -> 1) turns |00> into (|00> + |11>) / sqrt(2).
Measuring gives 00 or 11 with equal probability, and never 01 or 10:
the two qubits are perfectly correlated.

The four Bell states come from optional X / Z gates before measurement:

    phi+ : (|00> + |11>) / sqrt(2)
    phi- : (|00> - |11>) / sqrt(2)
    psi+ : (|01> + |10>) / sqrt(2)
    psi- : (|01> - |10>) / sqrt(2)
"""

from __future__ import annotations

import argparse

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from qpo.backend import run_counts

BELL_STATES = ("phi+", "phi-", "psi+", "psi-")


def bell_circuit(kind: str = "phi+", measure: bool = True) -> QuantumCircuit:
    """Build a circuit that prepares one of the four Bell states."""
    if kind not in BELL_STATES:
        raise ValueError(f"kind must be one of {BELL_STATES}, got {kind!r}")

    qc = QuantumCircuit(2, 2 if measure else 0, name=f"bell_{kind}")
    if kind.startswith("psi"):
        qc.x(1)  # flip the target so we get |01> + |10>
    qc.h(0)
    qc.cx(0, 1)
    if kind.endswith("-"):
        qc.z(0)  # add the relative minus sign
    if measure:
        qc.measure([0, 1], [0, 1])
    return qc


def bell_statevector(kind: str = "phi+") -> Statevector:
    """Exact (noise-free) state, useful for checking the amplitudes."""
    return Statevector.from_instruction(bell_circuit(kind, measure=False))


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare and measure a Bell state.")
    parser.add_argument("--kind", choices=BELL_STATES, default="phi+")
    parser.add_argument("--shots", type=int, default=1024)
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()

    qc = bell_circuit(args.kind)
    print(qc.draw(output="text"))
    print("\nStatevector:", bell_statevector(args.kind).draw(output="text"))
    print("Counts:", run_counts(qc, shots=args.shots, seed=args.seed))


if __name__ == "__main__":
    main()
