"""Run every junior-stage demo once and print a short summary."""

from qpo.backend import run_counts
from qpo.junior.bell import BELL_STATES, bell_circuit
from qpo.junior.bernstein_vazirani import bv_circuit, classical_queries
from qpo.junior.grover import grover_circuit, success_probability

SEED = 42


def main() -> None:
    print("== Bell states ==")
    for kind in BELL_STATES:
        print(f"  {kind:5s}", run_counts(bell_circuit(kind), shots=1000, seed=SEED))

    print("\n== Grover's search ==")
    for target in ["11", "101", "0110", "11010"]:
        counts = run_counts(grover_circuit([target]), shots=2000, seed=SEED)
        p = success_probability(counts, [target])
        print(f"  target {target:6s} N={2 ** len(target):3d}  success={p:.3f}")

    print("\n== Bernstein-Vazirani ==")
    for secret in ["101", "1011", "110010101"]:
        counts = run_counts(bv_circuit(secret), shots=500, seed=SEED)
        found = max(counts, key=counts.get)
        print(f"  secret {secret:10s} found {found:10s} quantum=1 query, classical={classical_queries(secret)}")


if __name__ == "__main__":
    main()
