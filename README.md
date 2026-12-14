# Enigma Machine Simulator & Bombe-Inspired Cryptanalysis

A Python implementation of a simplified **Enigma I** cipher machine (**Phase 1**) and a **Bombe-inspired cryptanalysis toolkit** (**Phase 2**) using the Python standard library.

---

## Project Overview

This project models the historical Enigma I cryptographic workflow in two stages:

1. **Phase 1 — Machine Simulation (`enigma_starter_simplified.py`)**
   * Implements the reciprocal `Plugboard`, historical rotors (`I`, `II`, `III`) with fixed `A` ring settings, pre-encryption rotor stepping (including middle-rotor double-stepping), and `Reflector B`.
   * Enciphers and deciphers uppercase alphabetic messages while preserving rotor state and ignoring non-letter characters.

2. **Phase 2 — Bombe-Inspired Cryptanalysis (`bombe_starter_simplified.py`)**
   * Recovers unknown Enigma settings from intercepted ciphertexts using a known plaintext fragment (**crib**).
   * Filters impossible crib offsets via Enigma's no-self-encryption property, builds crib menus, performs exhaustive rotor searches when the plugboard is disabled, and propagates plugboard involution constraints across rotor core lookup tables.

---

## Repository Structure

```text
.
├── enigma_starter_simplified.py      # Phase 1: Enigma I simulator (Plugboard, Rotor, Reflector, EnigmaMachine)
├── bombe_starter_simplified.py       # Phase 2: Bombe-inspired cryptanalysis (TODOs 1–7)
├── test_bombe_public_simplified.py   # Public unit tests for Phase 2
├── test_bombe_student.py             # Custom student unit tests (edge cases, contradictions, short cribs)
├── phase2_intercepts_simplified.txt  # Synthetic classroom intercepts (Intercept A & Intercept B)
└── README.md                         # Project documentation and workflow summary
```

---

## Cryptanalysis Workflow (Phase 2)

1. **Normalize & Align Cribs (`crib_alignments`)**
   * Strip non-alphabetic characters and slide the crib across the ciphertext.
   * Discard any offset where a plaintext letter aligns with the identical ciphertext letter ($P_i = C_i$), exploiting the fact that an Enigma reflector never maps a letter to itself.
2. **Build the Crib Menu (`CribMenu`)**
   * Represent a valid alignment as a graph of position-labeled edges `(message_index, plaintext_letter, ciphertext_letter)`.
   * Compute vertex degrees (`degrees`) and select the highest-degree letter (`suggested_test_letter`) to maximize constraint propagation.
3. **Exhaustive Core Search (`search_no_plugboard`)**
   * When the plugboard is unstechered (`pairs=()`), test candidate rotor orders, starting windows, and valid alignments to collect all matching configurations.
4. **Precompute Rotor Core Tables (`_core_tables`)**
   * Sample the rotor-only involution permutation $R_i$ for each message index $0 \dots \text{last\_index}$ using Phase 1's `Rotor` and `Reflector` components.
5. **Constraint Propagation & Menu Execution (`propagate`, `run_menu`)**
   * Hypothesize a single plugboard mapping $S(\text{test\_letter}) = \text{guessed\_partner}$ and propagate $S(C_i) = R_i(S(P_i))$ along with reciprocal involution constraints ($S(x) = y \iff S(y) = x$).
   * Prune hypotheses that cause contradictions or exceed `max_pairs`, returning surviving partial stops.
6. **Full Key Verification (`CandidateChecker.check`)**
   * Instantiate a complete Phase 1 `EnigmaMachine` with candidate settings, decrypt the full ciphertext, and verify both the crib match and overall plaintext readability.

---

## Running the Simulators & Tests

Run all commands from the root of the repository (requires **Python 3.10+**):

### Interactive Enigma Simulator (Phase 1)
```bash
python enigma_starter_simplified.py
```

### Phase 2 Classroom Runner
```bash
python bombe_starter_simplified.py
```

### Doctests & Unit Tests
```bash
# Run Phase 1 & Phase 2 doctests
python -m doctest -v enigma_starter_simplified.py
python -m doctest -v bombe_starter_simplified.py

# Run Phase 2 public and student unit tests
python -m unittest -v test_bombe_public_simplified.py
python -m unittest -v test_bombe_student.py
```

---

## Git Commit History Workflow

The Phase 2 implementation is structured incrementally with one atomic commit per task:

| Commit | Task / Milestone | Description |
| :--- | :--- | :--- |
| **0** | Phase 2 Setup | Add Phase 2 starter files and intercept data |
| **1** | **TODO 1** | Implement `crib_alignments` with no-self-encryption filter |
| **2** | **TODO 2** | Implement `CribMenu.degrees` and `suggested_test_letter` |
| **3** | **TODO 3** | Implement exhaustive `search_no_plugboard` |
| **4** | **TODO 4** | Implement `_core_tables` rotor-only involution lookup |
| **5** | **TODO 5** | Implement reciprocal plugboard constraint propagation (`propagate`) |
| **6** | **TODO 6** | Implement `BombeSimulator.run_menu` to collect partial stops |
| **7** | **TODO 7** | Implement `CandidateChecker.check` for full key verification |
| **8** | Unit Tests | Add `test_bombe_student.py` covering invalid cribs, contradictions, and false positives |