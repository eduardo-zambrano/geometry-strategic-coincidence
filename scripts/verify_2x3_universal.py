"""
Replicates Theorem 5.1 (Universal 2x3 realization), Corollary 5.2
(Extremization by an unused action), and Example 5.3 (numerical instance).

Part 1 (symbolic, general (a,b,c,d)):
  For symbolic a, b, c, d and Delta = a*d - b*c, construct the game

      A(P) = [[ b, -a, 0],        B(P) = [[ c+d,  d, 0],
              [ 0,  0, 0]]                [-a-b, -b, 0]]

  and verify, as polynomial identities:
    - the obedience gains at P-hat = [[a,b,0],[c,d,0]] are
        R1->2 = 0, R2->1 = Delta, C1->2 = 0, C2->1 = Delta,
        C1->3 = Delta, C2->3 = 0,
      with the column-3 deviations vacuous (zero left-hand side);
    - the active matrix M(P) = [simplex; R1->2; C1->2; C2->3] restricted to
      the support coordinates has det M(P) = -a*b*(a+b+c+d);
    - M(P) * (a,b,c,d)^T = (a+b+c+d, 0, 0, 0)^T, so when a+b+c+d = 1 the
      embedded distribution is the unique solution of the active system.

Part 2 (exact rational arithmetic, several instances):
  For each strictly positive non-product (a,b,c,d) with a*d - b*c > 0
  (including Example 5.3's (1/6, 1/6, 1/6, 1/2)), verify by direct
  computation with the ce_polytope utilities that P-hat is a correlated
  equilibrium (is_ce), a vertex (is_vertex_mxn), and non-product
  (is_product_matrix is False), and that the cycle imbalance equals
  a*d - b*c.

Part 3 (Corollary 5.2, extremization by an unused action):
  Deleting column 3 yields a 2x2 subgame G0.  Verify that P = [[a,b],[c,d]]
  is a correlated equilibrium of G0 (R1->2 and C1->2 bind; R2->1 and C2->1
  have slack Delta), is non-product, and is NOT among the exactly
  enumerated vertices of CE(G0): the unused third column is what makes the
  same on-support distribution extreme.
"""
from sympy import symbols, expand, simplify, Rational, Matrix
from ce_polytope import (ce_constraints_2x2, ce_vertices_2x2, is_product,
                         is_ce, is_vertex_mxn, is_product_matrix)


def constructed_game(a, b, c, d):
    """The game (A(P), B(P)) of Theorem 5.1, for numeric or symbolic entries."""
    A = [[b, -a, 0],
         [0, 0, 0]]
    B = [[c + d, d, 0],
         [-a - b, -b, 0]]
    return A, B


def obedience_gains_2x3(P, A, B):
    """All twelve one-shot deviation gains sum_{k} P[i][k]*(payoff diffs),
    computed symbolically or numerically. Returns dict label -> expression."""
    gains = {}
    m, n = 2, 3
    for i in range(m):
        for ip in range(m):
            if i == ip:
                continue
            g = sum(P[i][j] * (A[i][j] - A[ip][j]) for j in range(n))
            gains[f"R{i+1}->{ip+1}"] = expand(g)
    for j in range(n):
        for jp in range(n):
            if j == jp:
                continue
            g = sum(P[i][j] * (B[i][j] - B[i][jp]) for i in range(m))
            gains[f"C{j+1}->{jp+1}"] = expand(g)
    return gains


def part1_symbolic():
    print("-" * 60)
    print("Part 1: symbolic verification of Theorem 5.1 for general (a,b,c,d)")
    print("-" * 60)
    a, b, c, d = symbols("a b c d", positive=True)
    Delta = a * d - b * c
    A, B = constructed_game(a, b, c, d)
    Phat = [[a, b, 0],
            [c, d, 0]]

    gains = obedience_gains_2x3(Phat, A, B)
    expected = {
        "R1->2": 0, "R2->1": Delta,
        "C1->2": 0, "C2->1": Delta,
        "C1->3": Delta, "C2->3": 0,
        "C3->1": 0, "C3->2": 0,   # vacuous: column 3 never recommended
    }
    for lbl, want in expected.items():
        got = gains[lbl]
        assert simplify(got - want) == 0, (lbl, got, want)
        print(f"  gain {lbl:7s} = {got}    (expected {want})")

    # Active matrix on the support coordinates (p11, p12, p21, p22):
    # simplex; R1->2; C1->2; C2->3.
    M = Matrix([
        [1, 1, 1, 1],
        [b, -a, 0, 0],
        [c, 0, -a, 0],
        [0, d, 0, -b],
    ])
    det = expand(M.det())
    target = expand(-a * b * (a + b + c + d))
    assert simplify(det - target) == 0, (det, target)
    print(f"  det M(P) = {det} = -ab(a+b+c+d)  (nonzero for a,b > 0)")

    rhs = expand(M * Matrix([a, b, c, d]))
    assert simplify(rhs[0] - (a + b + c + d)) == 0
    assert all(simplify(rhs[k]) == 0 for k in (1, 2, 3))
    print("  M(P)(a,b,c,d)^T = (a+b+c+d, 0, 0, 0)^T: the embedded")
    print("  distribution solves the active system, uniquely when a+b+c+d=1.")
    print("Part 1 passed: all identities of Theorem 5.1 hold symbolically.")


def part2_instances():
    print()
    print("-" * 60)
    print("Part 2: exact rational verification on concrete instances")
    print("-" * 60)
    instances = [
        (Rational(1, 6), Rational(1, 6), Rational(1, 6), Rational(1, 2)),  # Ex 5.3
        (Rational(1, 4), Rational(1, 8), Rational(1, 8), Rational(1, 2)),
        (Rational(1, 3), Rational(1, 6), Rational(1, 4), Rational(1, 4)),
        (Rational(2, 5), Rational(1, 5), Rational(1, 5), Rational(1, 5)),
        (Rational(1, 2), Rational(1, 10), Rational(1, 10), Rational(3, 10)),
    ]
    for k, (a, b, c, d) in enumerate(instances):
        assert a + b + c + d == 1
        Delta = a * d - b * c
        assert Delta > 0, "instances must satisfy a*d - b*c > 0"
        A, B = constructed_game(a, b, c, d)
        Phat = [[a, b, 0],
                [c, d, 0]]
        ok, msg = is_ce(Phat, A, B)
        assert ok, msg
        is_v, active = is_vertex_mxn(Phat, A, B)
        assert is_v, "P-hat is not a vertex"
        assert not is_product_matrix(Phat), "P-hat unexpectedly product"
        tag = "  <- Example 5.3" if k == 0 else ""
        print(f"  (a,b,c,d) = ({a},{b},{c},{d}):  CE ok, vertex ok "
              f"(active: {active}), non-product, imbalance = {Delta}{tag}")
    print(f"Part 2 passed: all {len(instances)} instances are non-product "
          f"CE vertices, as Theorem 5.1 asserts.")


def part3_extremization():
    print()
    print("-" * 60)
    print("Part 3: Corollary 5.2 — the unused action extremizes the target")
    print("-" * 60)
    a, b, c, d = (Rational(1, 6), Rational(1, 6), Rational(1, 6), Rational(1, 2))
    Delta = a * d - b * c
    # 2x2 subgame G0: delete column 3.
    A0 = [[b, -a],
          [0, 0]]
    B0 = [[c + d, d],
          [-a - b, -b]]
    P = (a, b, c, d)   # flattened (p11, p12, p21, p22)

    ineqs, labels, _ = ce_constraints_2x2(A0, B0)
    vals = {lbl: sum(v[k] * P[k] for k in range(4))
            for v, lbl in zip(ineqs, labels)}
    assert vals["R1->2"] == 0 and vals["C1->2"] == 0
    assert vals["R2->1"] == Delta and vals["C2->1"] == Delta
    assert all(vals[f"p{i}{j}>=0"] > 0 for i in (1, 2) for j in (1, 2))
    print(f"  In G0: R1->2 = C1->2 = 0 (bind); R2->1 = C2->1 = {Delta} (slack)")
    print("  => P is a correlated equilibrium of the 2x2 subgame G0.")

    assert not is_product(P)
    verts0 = ce_vertices_2x2(A0, B0)
    assert P not in verts0, "P should NOT be a vertex of CE(G0)"
    # Lemma 4.1: every non-product vertex of a 2x2 CE polytope has exactly
    # three positive cells; in particular no full-support vertex is
    # non-product.  (G0 itself is a coordination-type game, so it does have
    # three-cell support-hole vertices -- but P is not one of them.)
    for v in verts0:
        if not is_product(v):
            assert sum(1 for x in v if x > 0) == 3, \
                "non-product vertex of CE(G0) must have three-cell support"
        assert not (all(x > 0 for x in v) and not is_product(v)), \
            "no full-support non-product vertex can exist (Lemma 4.1)"
    n_nonprod = sum(1 for v in verts0 if not is_product(v))
    print(f"  CE(G0) has {len(verts0)} vertices ({n_nonprod} non-product, "
          "each with three-cell support, as Lemma 4.1 requires);")
    print("  the full-support non-product target P is not among them.")
    print("  Restoring the zero-probability third column makes the same")
    print("  on-support distribution a vertex (Part 2, first instance).")
    print("Part 3 passed: the added action does not make the target feasible;")
    print("it makes it extreme (Corollary 5.2).")


def main():
    print("=" * 60)
    print("Universal 2x3 realization — Theorem 5.1, Corollary 5.2, Example 5.3")
    print("=" * 60)
    part1_symbolic()
    part2_instances()
    part3_extremization()
    print()
    print("All assertions passed. Theorem 5.1, Corollary 5.2, and Example 5.3")
    print("are reproduced exactly.")


if __name__ == "__main__":
    main()
