"""Shared simulator helpers so every demo runs the same way."""

from __future__ import annotations

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator


def get_simulator(seed: int | None = None) -> AerSimulator:
    """Return a local Aer simulator. No account or paid compute needed."""
    options = {}
    if seed is not None:
        options["seed_simulator"] = seed
    return AerSimulator(**options)


def run_counts(circuit: QuantumCircuit, shots: int = 1024, seed: int | None = None) -> dict[str, int]:
    """Transpile and run a circuit, returning measurement counts."""
    sim = get_simulator(seed)
    compiled = transpile(circuit, sim, seed_transpiler=seed)
    result = sim.run(compiled, shots=shots).result()
    return result.get_counts()
