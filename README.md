# Quantum Portfolio Optimization

![tests](https://github.com/InevitableSid/quantum-portfolio-optimization/actions/workflows/tests.yml/badge.svg)

Quantum computing for finance, built up one stage at a time: from the first entangled
qubit pair to QAOA portfolio optimization and quantum option pricing.
Everything runs on a **free local simulator** (Qiskit Aer). No account or paid compute needed.

## Roadmap

| Stage | Goal | Status |
|---|---|---|
| **Junior** | Core building blocks on a simulator: Bell states, Grover's search, Bernstein-Vazirani | ✅ done |
| **Mid** | QAOA portfolio optimization on real stock price data, benchmarked against a classical optimizer | 🔜 next |
| **Senior** | Quantum amplitude estimation for option pricing vs. Monte Carlo, noise mitigation, runs on real IBM hardware | 📋 planned |

Why this path: Grover's *amplitude amplification* is the engine inside *amplitude estimation*,
which gives a quadratic speed-up over Monte Carlo for pricing. The junior stage is the
foundation the finance stages are built on.

## Junior stage

| Demo | What it shows | Result on the simulator |
|---|---|---|
| [`bell.py`](src/qpo/junior/bell.py) | Entanglement: all four Bell states | `phi+` only ever measures `00` or `11`, about 50/50 |
| [`grover.py`](src/qpo/junior/grover.py) | Search an unsorted space of N items in ~√N steps | finds the marked item with >93% probability for N = 8 to 32 |
| [`bernstein_vazirani.py`](src/qpo/junior/bernstein_vazirani.py) | Recover an n-bit secret with 1 query instead of n | 100% correct on every shot |

## Quick start

```bash
git clone https://github.com/InevitableSid/quantum-portfolio-optimization.git
cd quantum-portfolio-optimization
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

pytest -q                                   # run the test suite
python scripts/run_junior.py                # run every junior demo
python -m qpo.junior.bell --kind psi-       # one Bell state, with circuit diagram
python -m qpo.junior.grover 1011 --seed 1   # search 16 states for 1011
python -m qpo.junior.bernstein_vazirani 110101
```

Sample output of `scripts/run_junior.py`:

```
== Grover's search ==
  target 11     N=  4  success=1.000
  target 101    N=  8  success=0.954
  target 0110   N= 16  success=0.966
  target 11010  N= 32  success=1.000

== Bernstein-Vazirani ==
  secret 110010101  found 110010101  quantum=1 query, classical=9
```

## Project layout

```
src/qpo/
  backend.py              # shared Aer simulator helpers
  junior/                 # stage 1 demos
tests/                    # pytest suite, run in CI on Python 3.11 to 3.13
scripts/run_junior.py     # one-shot demo runner
```

## Compute plan

| Stage | Where it runs | Cost |
|---|---|---|
| Junior, Mid | Qiskit Aer on a laptop (up to ~25 to 30 qubits) | free |
| Bigger circuits | Google Colab or Kaggle GPU with `qiskit-aer-gpu` or NVIDIA CUDA-Q | free |
| Senior hardware runs | IBM Quantum Open Plan (about 10 QPU minutes a month) | free |
| Optional | Amazon Braket or Azure Quantum | paid / credits |

## Stack

Python 3.11+, [Qiskit](https://www.ibm.com/quantum/qiskit) 2.x, Qiskit Aer, pytest, GitHub Actions.

## License

MIT
