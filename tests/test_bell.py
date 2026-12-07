import numpy as np
import pytest

from qpo.backend import run_counts
from qpo.junior.bell import BELL_STATES, bell_circuit, bell_statevector

S = 1 / np.sqrt(2)
EXPECTED = {
    # amplitudes in Qiskit's little-endian order: |00>, |01>, |10>, |11>
    "phi+": [S, 0, 0, S],
    "phi-": [S, 0, 0, -S],
    "psi+": [0, S, S, 0],
    "psi-": [0, S, -S, 0],
}


@pytest.mark.parametrize("kind", BELL_STATES)
def test_statevector_amplitudes(kind):
    sv = bell_statevector(kind)
    # global phase does not matter physically
    assert sv.equiv(np.array(EXPECTED[kind]))


def test_phi_plus_only_correlated_outcomes():
    counts = run_counts(bell_circuit("phi+"), shots=2000, seed=7)
    assert set(counts) <= {"00", "11"}
    assert abs(counts.get("00", 0) - counts.get("11", 0)) < 200


def test_psi_plus_only_anticorrelated_outcomes():
    counts = run_counts(bell_circuit("psi+"), shots=2000, seed=7)
    assert set(counts) <= {"01", "10"}


def test_rejects_unknown_kind():
    with pytest.raises(ValueError):
        bell_circuit("chi+")
