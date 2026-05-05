# Replication code: *The Geometry of Strategic Coincidence*

This repository contains exact-arithmetic verification code for the
computational and worked-example claims of the paper

> Eduardo Zambrano. *The Geometry of Strategic Coincidence.*

The paper studies finite games for which the set of correlated equilibria
$\mathrm{CE}(G)$ coincides with the convex hull of Nash equilibrium
distributions $\mathrm{conv}(\mathrm{NE}(G))$ — a property the paper calls
*strategic coincidence*. This repository's purpose is to let any reader
independently reproduce every numerical claim, every worked example, and
every computational table in the paper.

All computations use `sympy` rationals: there is no floating-point
arithmetic anywhere in the verification path. Each script ends with hard
`assert` statements that fail loudly if any number drifts from the paper's
stated value. A successful run prints "All assertions passed" or equivalent.

## Quick start

```bash
pip install -r requirements.txt
bash run_all.sh
```

End-to-end runtime is on the order of a minute on a modern laptop, dominated
by the 576-game enumeration.

## What is verified

| # | Script | Reproduces |
|---|---|---|
| 1 | `verify_576_enumeration.py` | Section 7.1 and Table 1: the 504/72 split across all 576 ordinal 2×2 games, plus every sub-count of the mutually-exclusive partition |
| 2 | `verify_2x2_classification.py` | The worked examples of Section 4.6 and Appendix B (Matching Pennies, Prisoner's Dilemma, complete indifference, symmetric coordination, the degenerate non-CI/non-CS example) and the Battle of the Sexes used in Figure 1 |
| 3 | `verify_3x3_example.py` | Example 5.4 and Proposition 5.5: the 3×3 game with a rectangular-support non-product CE vertex, all twelve obedience inequalities, the active 9×9 vertex condition, and the symbolic open-set persistence claim. Also reproduces Appendix C's determinant calculation |
| 4 | `verify_certificate_dichotomy.py` | Theorem 5.6: each of the three alternatives (non-rectangular, rank-one-forcing, generically non-product) demonstrated on concrete certificates |
| 5 | `verify_pretightness_remark.py` | The counterexample of Section 6.1, Remark 6.4: the game $A = B = \begin{pmatrix} 1 & 0 \\ 0 & 0 \end{pmatrix}$ is strategically coincident but not pre-tight |

## Method

The core utility is `scripts/ce_polytope.py`, which implements:

- **Exact CE polytope vertex enumeration for 2×2 games** by brute-force
  enumeration of all 56 candidate basic feasible solutions (combinations
  of 3 active inequalities chosen from 8). Each candidate is solved via
  `Matrix.solve` over the rationals, then tested against all 8
  inequalities for feasibility. This is exhaustive and deterministic.

- **CE constraint generation for $m \times n$ games**. Every nonnegativity
  constraint and every one-shot deviation IC inequality is built explicitly
  as a coefficient vector in $\mathbb{Q}^{mn}$.

- **Vertex test for $m \times n$ games**: given a candidate distribution
  $P$, find the set of inequalities active at $P$ and check whether some
  $(mn-1)$-element subset, together with the simplex equation, has rank
  $mn$. If so, $P$ is a vertex.

- **Productness test**: a nonnegative matrix $P$ is product iff every
  $2 \times 2$ minor $p_{ij}p_{i'j'} - p_{ij'}p_{i'j}$ vanishes. This is
  equivalent to the rectangular-support / cycle-balance decomposition of
  the paper's Lemma 5.2.

Every claim in the verifier scripts is checked exactly, using these
primitives. There is no Monte Carlo, no LP solver, no numerical tolerance.

## Key reproducible numbers

Running `verify_576_enumeration.py` produces, exactly:

```
Total games:                                  576
CE = conv(NE):                                504
CE != conv(NE):                                72

Table 1 partition (mutually exclusive):
  Dominance-solvable, excl. CI/CS:            400
  Unique mixed NE (no pure NE), excl. CS:      64
  Common-interest with strategic coincidence:  16
  Constant-sum:                                24
                                              ---
  Subtotal CE = conv(NE):                     504

  Coordination games (incl. 8 CI):             36
  Anti-coordination games:                     36
                                              ---
  Subtotal CE strict containing conv(NE):      72
```

Running `verify_3x3_example.py` confirms that the joint distribution
$$P = \begin{pmatrix} 1/6 & 1/6 & 0 \\ 1/6 & 1/2 & 0 \\ 0 & 0 & 0 \end{pmatrix}$$
is a CE vertex of the game in Example 5.4, has rectangular support
$\{1,2\} \times \{1,2\}$, and has cycle imbalance $p_{11}p_{22} - p_{12}p_{21} = 1/18$.
The 4×4 certificate matrix has determinant $-6$. Open-set persistence is
demonstrated by symbolic perturbation in $\epsilon$.

Running `verify_certificate_dichotomy.py` symbolically confirms that the
generic 2×2 full-support certificate has cycle-imbalance polynomial
identically zero in $(d_1, d_2, e_1, e_2)$ — placing every such certificate
in case (ii) of Theorem 5.6 — while the 3×3 certificate of Example 5.4 has
cycle-imbalance polynomial
$$\frac{bdfg(-ad + bc)}{Q^2}$$
which is non-identically zero, placing the certificate in case (iii). At
the specific values $(a,b,c,d,f,g) = (1, -1, -3, 1, 1, -1)$ corresponding
to Example 5.4, this evaluates to $1/18$ as expected.

## Repository layout

```
.
├── README.md                          this file
├── LICENSE                            MIT
├── requirements.txt                   sympy
├── run_all.sh                         runs all five scripts in order
└── scripts/
    ├── ce_polytope.py                 shared utilities (exact CE vertex
    │                                  enumeration, productness tests)
    ├── verify_576_enumeration.py      Section 7.1, Table 1
    ├── verify_2x2_classification.py   Section 4.6, Appendix B
    ├── verify_3x3_example.py          Example 5.4, Proposition 5.5,
    │                                  Appendix C
    ├── verify_certificate_dichotomy.py Theorem 5.6 (three cases)
    └── verify_pretightness_remark.py  Remark 6.4
```

## Reading the scripts

Every script is self-contained and runnable from the `scripts/` directory.
Each begins with a docstring explaining which paper claim it reproduces and
what numerical or symbolic identities it asserts. Each ends with one or
more `assert` statements that fail noisily if any value diverges from the
paper.

The scripts are designed to be read alongside the paper. References take
the form *Section X*, *Theorem X.Y*, *Example X.Y*, *Appendix X*, and
should be self-explanatory once the paper is in hand.

## Requirements

- Python 3.9 or later
- `sympy >= 1.12`

No other dependencies. The 576-game enumeration runs in well under a
minute on a 2020-era laptop.

## Citation

If you use this code or build on the verification methodology, please cite
the paper. The replication code itself is released under the MIT License
(see `LICENSE`).

## Issues and contact

Bug reports and reproducibility questions are welcome via the GitHub
issue tracker. For questions about the paper itself, contact the author
directly.
