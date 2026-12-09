import pytest

from qpo.backend import run_counts
from qpo.junior.bernstein_vazirani import bv_circuit, bv_oracle, classical_queries


@pytest.mark.parametrize("secret", ["1", "0", "101", "0000", "1011", "110010101"])
def test_recovers_secret_every_shot(secret):
    counts = run_counts(bv_circuit(secret), shots=256, seed=11)
    assert counts == {secret: 256}


def test_oracle_uses_one_cnot_per_set_bit():
    ops = bv_oracle("10110").count_ops()
    assert ops.get("cx", 0) == 3


def test_classical_query_count():
    assert classical_queries("1011") == 4


@pytest.mark.parametrize("bad", ["", "12", "abc"])
def test_rejects_bad_secret(bad):
    with pytest.raises(ValueError):
        bv_circuit(bad)
