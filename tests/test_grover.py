import pytest
from qiskit.quantum_info import Operator, Statevector

from qpo.backend import run_counts
from qpo.junior.grover import (
    grover_circuit,
    optimal_iterations,
    oracle,
    success_probability,
)


@pytest.mark.parametrize("target", ["00", "01", "10", "11"])
def test_two_qubit_search_is_exact(target):
    # with N=4 and one marked state, a single iteration hits it with certainty
    counts = run_counts(grover_circuit([target]), shots=500, seed=1)
    assert counts == {target: 500}


@pytest.mark.parametrize("target", ["101", "0110", "11010"])
def test_larger_search_finds_target(target):
    counts = run_counts(grover_circuit([target]), shots=2000, seed=3)
    assert max(counts, key=counts.get) == target
    assert success_probability(counts, [target]) > 0.9


def test_two_marked_states():
    targets = ["011", "110"]
    counts = run_counts(grover_circuit(targets), shots=2000, seed=5)
    assert success_probability(counts, targets) > 0.9


def test_oracle_flips_only_marked_phase():
    op = Operator(oracle(["10"]))
    for i in range(4):
        basis = Statevector.from_int(i, 4)
        out = basis.evolve(op)
        sign = -1 if format(i, "02b") == "10" else 1
        assert out.equiv(basis) and abs(out.inner(basis) - sign) < 1e-9


def test_optimal_iterations():
    assert optimal_iterations(2) == 1
    assert optimal_iterations(3) == 2
    assert optimal_iterations(4) == 3
    assert optimal_iterations(10) == 25


def test_rejects_bad_targets():
    with pytest.raises(ValueError):
        grover_circuit(["10", "1"])
    with pytest.raises(ValueError):
        grover_circuit(["1a"])
