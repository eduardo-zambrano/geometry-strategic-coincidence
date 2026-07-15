# Replication code: *When Is Every Correlated Equilibrium a Mixture of Nash Equilibria?*

This repository contains exact-arithmetic verification code for the
computational and worked-example claims of the paper

> Eduardo Zambrano. *When Is Every Correlated Equilibrium a Mixture of Nash Equilibria?*

The paper studies finite games for which the set of correlated equilibria
$\mathrm{CE}(G)$ coincides with the convex hull of Nash equilibrium
distributions $\mathrm{conv}(\mathrm{NE}(G))$ — a property the paper calls
*strategic coincidence* — and proves a universal realization theorem: every
strictly positive non-product $2\times2$ distribution is a robust extreme
correlated equilibrium of an explicit $2\times3$ game. This repository's
purpose is to let any reader independently reproduce the numerical claims,
worked examples, and computational tables in the paper.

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
| 1 | `verify_576_enumeration.py` | Section 8.1 and Table 1 (Section 4.2): the 504/72 split across all 576 ordinal 2×2 games, every sub-count of the mutually-exclusive partition, and the cross-check that the closed-form test of Proposition A.1 (Table 2) reproduces the enumerated non-product vertex sets exactly — 0 mismatches, 144 non-product vertices (two per strict-inclusion class) |
| 2 | `verify_2x2_classification.py` | The worked examples of Section 4.3 and Appendix B (Matching Pennies, Prisoner's Dilemma, complete indifference, symmetric coordination, the non-CI/non-CS example) and the Battle of the Sexes used in Figure 1 |
| 3 | `verify_2x3_universal.py` | Theorem 5.1 (universal 2×3 realization) verified symbolically for general $(a,b,c,d)$; Example 5.3 and four further instances verified in exact rational arithmetic; Corollary 5.2 (the unused action extremizes an already-feasible target) |
| 4 | `verify_3x3_example.py` | Example 6.4 and Proposition 6.5: the 3×3 game with a rectangular-support non-product CE vertex, all twelve obedience inequalities, the active vertex condition with certificate determinant −6, and the symbolic open-set persistence claim |
| 5 | `verify_certificate_dichotomy.py` | Theorem 6.2: each of the three alternatives (non-rectangular, rank-one-forcing, generically non-product) demonstrated on concrete certificates |
| 6 | `verify_pretightness_remark.py` | Example 7.1 and Section 7.4: the game $A = B = \begin{pmatrix} 1 & 0 \\ 0 & 0 \end{pmatrix}$ satisfies CE = conv(NE) but is not pre-tight |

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
  the paper's Lemma 3.5.

Every claim in the verifier scripts is checked exactly, using these
primitives. The universal 2×3 construction is additionally verified
symbolically (sympy symbols) as a polynomial identity in $(a,b,c,d)$.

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

Cross-check of Proposition A.1 (Table 2) against enumeration:
  Classes with mismatched non-product vertex sets: 0
  Total non-product vertices (matched exactly):    144
```

Running `verify_2x3_universal.py` confirms symbolically that, for the game
of Theorem 5.1, the obedience gains at the embedded distribution are
$(0, \Delta, 0, \Delta, \Delta, 0)$ with $\Delta = ad - bc$, that the active
certificate matrix has determinant $-ab(a+b+c+d)$, and that the embedded
distribution is the unique solution of the active system. For Example 5.3's
instance $(a,b,c,d) = (1/6, 1/6, 1/6, 1/2)$ (and four further instances) the
embedded distribution is confirmed to be a non-product CE vertex by exact
rational vertex testing, with cycle imbalance $1/18$. Deleting the third
column, the same distribution is a correlated equilibrium — but not a
vertex — of the $2\times2$ subgame, confirming Corollary 5.2.

Running `verify_3x3_example.py` confirms that the joint distribution
$$P = \begin{pmatrix} 1/6 & 1/6 & 0 \\ 1/6 & 1/2 & 0 \\ 0 & 0 & 0 \end{pmatrix}$$
is a CE vertex of the game in Example 6.4, has rectangular support
$\{1,2\} \times \{1,2\}$, and has cycle imbalance $p_{11}p_{22} - p_{12}p_{21} = 1/18$.
The 4×4 certificate matrix has determinant $-6$. Open-set persistence is
demonstrated by symbolic perturbation in $\epsilon$.

Running `verify_certificate_dichotomy.py` symbolically confirms that the
generic 2×2 full-support certificate has cycle-imbalance polynomial
identically zero in $(d_1, d_2, e_1, e_2)$ — placing every such certificate
in case (ii) of Theorem 6.2 — while the 3×3 certificate of Example 6.4 has
cycle-imbalance polynomial
$$\frac{bdfg(-ad + bc)}{Q^2}$$
which is non-identically zero, placing the certificate in case (iii). At
the specific values $(a,b,c,d,f,g) = (1, -1, -3, 1, 1, -1)$ corresponding
to Example 6.4, this evaluates to $1/18$ as expected.

## Repository layout

```
.
├── README.md                          this file
├── LICENSE                            MIT
├── requirements.txt                   sympy
├── run_all.sh                         runs all six scripts in order
└── scripts/
    ├── ce_polytope.py                 shared utilities (exact CE vertex
    │                                  enumeration, productness tests)
    ├── verify_576_enumeration.py      Section 8.1, Table 1, Prop A.1 cross-check
    ├── verify_2x2_classification.py   Section 4.3, Appendix B
    ├── verify_2x3_universal.py        Theorem 5.1, Corollary 5.2, Example 5.3
    ├── verify_3x3_example.py          Example 6.4, Proposition 6.5
    ├── verify_certificate_dichotomy.py Theorem 6.2 (three cases)
    └── verify_pretightness_remark.py  Example 7.1, Section 7.4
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
