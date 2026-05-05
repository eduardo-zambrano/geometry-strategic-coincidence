"""
Replicates Section 7.1 and Table 1 of the paper.

Enumerates all 576 ordinal equivalence classes of 2x2 bimatrix games (i.e.,
all pairs of strict orderings of four payoff values), computes the CE polytope
vertices for each, and tests CE = conv(NE) via Theorem 3.1 (every CE vertex
is product).

Reproduces:
  - Total: 576
  - CE = conv(NE): 504
  - CE != conv(NE): 72 (precisely the coordination + anti-coordination games)
  - Sub-counts in Table 1: 400 DS-only, 64 unique-mixed-NE-only, 16 CI-only,
    24 CS-only, 36 coordination, 36 anti-coordination
"""
from sympy import Rational
from itertools import permutations
from ce_polytope import ce_vertices_2x2, is_product, equals_conv_NE_2x2


def all_ordinal_2x2():
    """Yield all 576 ordinal 2x2 games (24 row orderings x 24 col orderings)."""
    for ap in permutations([1, 2, 3, 4]):
        A = [[ap[0], ap[1]], [ap[2], ap[3]]]
        for bp in permutations([1, 2, 3, 4]):
            B = [[bp[0], bp[1]], [bp[2], bp[3]]]
            yield A, B


def classify(A, B):
    """Classify a 2x2 game into the categories used in Table 1."""
    A = [[Rational(x) for x in row] for row in A]
    B = [[Rational(x) for x in row] for row in B]

    # Pure NE: (i,j) such that row i is best-response to col j and vice versa
    pures = []
    for i in (0, 1):
        for j in (0, 1):
            row_br = A[i][j] >= A[1 - i][j]
            col_br = B[i][j] >= B[i][1 - j]
            if row_br and col_br:
                pures.append((i, j))

    # Common interest: A == B
    ci = (A == B)
    # Constant sum: A + B is constant matrix
    s00 = A[0][0] + B[0][0]
    cs = (A[0][1] + B[0][1] == s00 == A[1][0] + B[1][0] == A[1][1] + B[1][1])

    # Dominance solvable: at least one player has a strictly dominant action
    row_dom = (A[0][0] > A[1][0] and A[0][1] > A[1][1]) or \
              (A[1][0] > A[0][0] and A[1][1] > A[0][1])
    col_dom = (B[0][0] > B[0][1] and B[1][0] > B[1][1]) or \
              (B[0][1] > B[0][0] and B[1][1] > B[1][0])
    ds = row_dom or col_dom

    n_pures = len(pures)
    coordination = n_pures == 2 and set(pures) == {(0, 0), (1, 1)}
    anti_coord = n_pures == 2 and set(pures) == {(0, 1), (1, 0)}

    return {
        "ci": ci, "cs": cs, "ds": ds,
        "n_pure_ne": n_pures,
        "coordination": coordination, "anti_coord": anti_coord,
    }


def main():
    total = 0
    eq = 0
    coord = 0
    anti = 0
    ci_total = cs_total = ds_total = 0
    ci_in_eq = cs_in_eq = 0
    ci_and_cs = 0
    ds_and_ci = ds_and_cs = 0
    ds_only_in_eq = 0   # DS, neither CI nor CS, in eq bucket
    unique_mixed_in_eq = 0  # No pure NE and not CS, in eq bucket

    for A, B in all_ordinal_2x2():
        total += 1
        cls = classify(A, B)
        eq_here = equals_conv_NE_2x2(A, B)
        if eq_here:
            eq += 1
        if cls["ci"]:
            ci_total += 1
            if eq_here:
                ci_in_eq += 1
        if cls["cs"]:
            cs_total += 1
            if eq_here:
                cs_in_eq += 1
        if cls["ds"]:
            ds_total += 1
            if cls["ci"]:
                ds_and_ci += 1
            if cls["cs"]:
                ds_and_cs += 1
        if cls["ci"] and cls["cs"]:
            ci_and_cs += 1
        if cls["coordination"]:
            coord += 1
        if cls["anti_coord"]:
            anti += 1
        # DS-only in eq (excluding CI/CS)
        if eq_here and cls["ds"] and not cls["ci"] and not cls["cs"]:
            ds_only_in_eq += 1
        # Unique-mixed-NE in eq (no pure NE, not CS)
        if eq_here and cls["n_pure_ne"] == 0 and not cls["cs"]:
            unique_mixed_in_eq += 1

    print("=" * 60)
    print("576-game ordinal 2x2 enumeration — paper Section 7.1, Table 1")
    print("=" * 60)
    print(f"Total games:                                  {total}")
    print(f"CE = conv(NE):                                {eq}")
    print(f"CE != conv(NE):                               {total - eq}")
    print()
    print("Table 1 partition (mutually exclusive):")
    print(f"  Dominance-solvable, excl. CI/CS:            {ds_only_in_eq}")
    print(f"  Unique mixed NE (no pure NE), excl. CS:     {unique_mixed_in_eq}")
    print(f"  Common-interest with strategic coincidence: {ci_in_eq}")
    print(f"  Constant-sum:                               {cs_in_eq}")
    print(f"  Subtotal CE = conv(NE):                     "
          f"{ds_only_in_eq + unique_mixed_in_eq + ci_in_eq + cs_in_eq}")
    print()
    print(f"  Coordination games (incl. 8 CI):            {coord}")
    print(f"  Anti-coordination games:                    {anti}")
    print(f"  Subtotal CE strict containing conv(NE):     {coord + anti}")
    print()
    print("Diagnostic counts:")
    print(f"  Common-interest total (any bucket):         {ci_total}")
    print(f"  Constant-sum total:                         {cs_total}")
    print(f"  CI ∩ CS:                                    {ci_and_cs}")
    print(f"  Dominance-solvable total:                   {ds_total}")
    print(f"  DS ∩ CI:                                    {ds_and_ci}")
    print(f"  DS ∩ CS:                                    {ds_and_cs}")
    print()

    # Assertions matching the paper
    assert total == 576
    assert eq == 504
    assert total - eq == 72
    assert coord == 36
    assert anti == 36
    assert ds_only_in_eq == 400
    assert unique_mixed_in_eq == 64
    assert ci_in_eq == 16
    assert cs_in_eq == 24
    assert ci_total == 24
    assert cs_total == 24
    assert ci_and_cs == 0
    assert ds_total == 432
    assert ds_and_ci == 16
    assert ds_and_cs == 16
    print("All assertions passed. The paper's claims are reproduced exactly.")


if __name__ == "__main__":
    main()
