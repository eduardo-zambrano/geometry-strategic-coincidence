"""
Replicates Section 8.1 and Table 1 (Section 4.2) of the paper.

Enumerates all 576 ordinal equivalence classes of 2x2 bimatrix games (i.e.,
all pairs of strict orderings of four payoff values), computes the CE polytope
vertices for each, and tests CE = conv(NE) via Theorem 3.1 (every CE vertex
is product).

Additionally cross-validates the closed-form algebraic test of
Proposition A.1 (Table 2) against the brute-force enumeration: for every
one of the 576 classes, the set of non-product CE vertices produced by the
four-case Cramer test must coincide, coordinate by coordinate in exact
rational arithmetic, with the set found by enumeration.

Reproduces:
  - Total: 576
  - CE = conv(NE): 504
  - CE != conv(NE): 72 (precisely the coordination + anti-coordination games)
  - Sub-counts in Table 1: 400 DS-only, 64 unique-mixed-NE-only, 16 CI-only,
    24 CS-only, 36 coordination, 36 anti-coordination
  - Algebraic/enumeration agreement on all 576 classes; the 72 strict-
    inclusion classes carry exactly two non-product vertices each (144 total)
"""
from sympy import Rational
from itertools import permutations
from ce_polytope import ce_vertices_2x2, is_product


def nonproduct_vertices_algebraic(A, B):
    """
    Non-product CE vertices via the closed-form test of Proposition A.1
    (Table 2 of the paper): for each omitted corner, the Cramer candidate
    with (a) nonzero determinant, (b) strictly positive support coordinates,
    and (c) the two complementary sign conditions.

    Returns a set of flattened 4-tuples (p11, p12, p21, p22).
    """
    A = [[Rational(x) for x in row] for row in A]
    B = [[Rational(x) for x in row] for row in B]
    d1 = A[0][0] - A[1][0]
    d2 = A[0][1] - A[1][1]
    e1 = B[0][0] - B[0][1]
    e2 = B[1][0] - B[1][1]
    zero = Rational(0)
    out = set()
    # Omit (2,2)
    D = d2 * e2 - d1 * e2 - e1 * d2
    if D != 0:
        p11, p12, p21 = d2 * e2 / D, -d1 * e2 / D, -e1 * d2 / D
        if p11 > 0 and p12 > 0 and p21 > 0 and d1 <= 0 and e1 <= 0:
            out.add((p11, p12, p21, zero))
    # Omit (1,1)
    D = d1 * e1 - d2 * e1 - e2 * d1
    if D != 0:
        p12, p21, p22 = -e2 * d1 / D, -d2 * e1 / D, d1 * e1 / D
        if p12 > 0 and p21 > 0 and p22 > 0 and d2 >= 0 and e2 >= 0:
            out.add((zero, p12, p21, p22))
    # Omit (1,2)
    D = d2 * e1 - d2 * e2 - d1 * e1
    if D != 0:
        p11, p21, p22 = -e2 * d2 / D, e1 * d2 / D, -d1 * e1 / D
        if p11 > 0 and p21 > 0 and p22 > 0 and d1 >= 0 and e2 <= 0:
            out.add((p11, zero, p21, p22))
    # Omit (2,1)
    D = d1 * e2 - d2 * e2 - e1 * d1
    if D != 0:
        p11, p12, p22 = -d2 * e2 / D, d1 * e2 / D, -e1 * d1 / D
        if p11 > 0 and p12 > 0 and p22 > 0 and d2 <= 0 and e1 >= 0:
            out.add((p11, p12, zero, p22))
    return out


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
    crosscheck_mismatches = 0
    nonproduct_vertices_total = 0

    for A, B in all_ordinal_2x2():
        total += 1
        cls = classify(A, B)
        verts = ce_vertices_2x2(A, B)
        nonprod_enum = {v for v in verts if not is_product(v)}
        eq_here = (len(nonprod_enum) == 0)
        if eq_here:
            eq += 1
        # Cross-check: Proposition A.1 (Table 2) closed-form test must
        # reproduce the enumerated non-product vertex set exactly.
        nonprod_alg = nonproduct_vertices_algebraic(A, B)
        if nonprod_alg != nonprod_enum:
            crosscheck_mismatches += 1
        nonproduct_vertices_total += len(nonprod_enum)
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
    print("576-game ordinal 2x2 enumeration — paper Section 8.1, Table 1")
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
    print("Cross-check of Proposition A.1 (Table 2) against enumeration:")
    print(f"  Classes with mismatched non-product vertex sets: "
          f"{crosscheck_mismatches}")
    print(f"  Total non-product vertices (matched exactly):    "
          f"{nonproduct_vertices_total}")
    print()

    # Assertions matching the paper
    assert crosscheck_mismatches == 0
    assert nonproduct_vertices_total == 2 * 72  # two per strict-inclusion class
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
