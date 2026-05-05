"""
Core utilities: exact CE polytope vertex enumeration for finite bimatrix games
using sympy rationals.

This module provides primitives used by the verification scripts. All
arithmetic is exact (sympy Rational), so the results are not subject to
floating-point error.
"""
from sympy import Rational, Matrix
from itertools import combinations


def ce_constraints_2x2(A, B):
    """
    Build the 8 CE inequality constraint vectors for a 2x2 bimatrix game.

    Returns a list of 8 length-4 lists (the linear functionals) and matching
    labels. Each functional represents an inequality "value >= 0" on the
    flattened distribution (p11, p12, p21, p22).

    Constraints (in order):
      0..3: nonnegativity p_ij >= 0
      4: row IC 1->2: d1*p11 + d2*p12 >= 0
      5: row IC 2->1: -d1*p21 - d2*p22 >= 0
      6: col IC 1->2: e1*p11 + e2*p21 >= 0
      7: col IC 2->1: -e1*p12 - e2*p22 >= 0
    """
    A = [[Rational(x) for x in row] for row in A]
    B = [[Rational(x) for x in row] for row in B]
    d1 = A[0][0] - A[1][0]
    d2 = A[0][1] - A[1][1]
    e1 = B[0][0] - B[0][1]
    e2 = B[1][0] - B[1][1]
    nonneg = [
        [1, 0, 0, 0],
        [0, 1, 0, 0],
        [0, 0, 1, 0],
        [0, 0, 0, 1],
    ]
    ic = [
        [d1, d2, 0, 0],
        [0, 0, -d1, -d2],
        [e1, 0, e2, 0],
        [0, -e1, 0, -e2],
    ]
    labels = ["p11>=0", "p12>=0", "p21>=0", "p22>=0",
              "R1->2", "R2->1", "C1->2", "C2->1"]
    return nonneg + ic, labels, (d1, d2, e1, e2)


def ce_vertices_2x2(A, B):
    """
    Enumerate all CE polytope vertices for a 2x2 game by brute force.

    A vertex is characterized by 3 active independent inequalities (besides
    the simplex equation sum p_ij = 1). We enumerate all C(8,3) = 56 triples,
    solve the linear system, and check feasibility against the remaining
    inequalities.

    Returns a set of 4-tuples of sympy Rationals.
    """
    ineqs, _, _ = ce_constraints_2x2(A, B)
    simplex = [1, 1, 1, 1]
    vertices = set()
    for trip in combinations(range(8), 3):
        M = [simplex] + [ineqs[i] for i in trip]
        rhs = [Rational(1)] + [Rational(0)] * 3
        Mm = Matrix(M)
        if Mm.det() == 0:
            continue
        sol = Mm.solve(Matrix(rhs))
        p = tuple(sol)
        # Check feasibility against all 8 inequalities
        feasible = True
        for ineq in ineqs:
            val = sum(ineq[k] * p[k] for k in range(4))
            if val < 0:
                feasible = False
                break
        if feasible:
            vertices.add(p)
    return vertices


def is_product(p):
    """A 2x2 distribution (p11,p12,p21,p22) is product iff p11*p22 = p12*p21."""
    p11, p12, p21, p22 = p
    return p11 * p22 == p12 * p21


def equals_conv_NE_2x2(A, B):
    """
    True iff CE(G) = conv(NE(G)) for the given 2x2 game.
    By Theorem 3.1 (paper), this is equivalent to: every CE vertex is product.
    """
    return all(is_product(v) for v in ce_vertices_2x2(A, B))


# === 3x3 (and general m x n) ===

def ce_constraints_mxn(A, B):
    """
    Build CE inequality constraints for an m x n bimatrix game.

    Distribution P is flattened in row-major order: index i*n + j.
    Returns (ineqs, labels, m, n).
    """
    m = len(A)
    n = len(A[0])
    A = [[Rational(x) for x in row] for row in A]
    B = [[Rational(x) for x in row] for row in B]
    ineqs = []
    labels = []
    # Nonneg
    for i in range(m):
        for j in range(n):
            v = [0] * (m * n)
            v[i * n + j] = 1
            ineqs.append(v)
            labels.append(f"p{i+1}{j+1}>=0")
    # Row IC: deviation i -> ip
    for i in range(m):
        for ip in range(m):
            if i == ip:
                continue
            v = [0] * (m * n)
            for j in range(n):
                v[i * n + j] = A[i][j] - A[ip][j]
            ineqs.append(v)
            labels.append(f"R{i+1}->{ip+1}")
    # Col IC: deviation j -> jp
    for j in range(n):
        for jp in range(n):
            if j == jp:
                continue
            v = [0] * (m * n)
            for i in range(m):
                v[i * n + j] = B[i][j] - B[i][jp]
            ineqs.append(v)
            labels.append(f"C{j+1}->{jp+1}")
    return ineqs, labels, m, n


def is_ce(P, A, B):
    """Check whether the m x n matrix P is a correlated equilibrium of (A, B)."""
    ineqs, _, m, n = ce_constraints_mxn(A, B)
    flat = [Rational(P[i][j]) for i in range(m) for j in range(n)]
    if sum(flat) != 1:
        return False, "does not sum to 1"
    for v, lbl in zip(ineqs, _ if False else [""] * len(ineqs)):
        # we don't have labels here, just check >= 0
        s = sum(v[k] * flat[k] for k in range(m * n))
        if s < 0:
            return False, "infeasible"
    return True, "ok"


def is_vertex_mxn(P, A, B):
    """
    Test whether the m x n joint distribution P is a CE vertex by counting
    independent active constraints.

    A vertex of the CE polytope (which lives in the (mn-1)-dim simplex) is
    determined by mn-1 independent active inequality constraints together
    with the simplex equation. Equivalently: we need a subset of mn-1 active
    inequalities such that the (mn) x (mn) matrix [simplex; ineqs] has rank mn.
    """
    ineqs, labels, m, n = ce_constraints_mxn(A, B)
    flat = [Rational(P[i][j]) for i in range(m) for j in range(n)]
    simplex = [1] * (m * n)
    # Find tight constraints
    tight_idx = []
    for k, ineq in enumerate(ineqs):
        if sum(ineq[t] * flat[t] for t in range(m * n)) == 0:
            tight_idx.append(k)
    # Try to find m*n - 1 tight that are independent with simplex
    target_rank = m * n
    needed = m * n - 1
    if len(tight_idx) < needed:
        return False, []
    for sub in combinations(tight_idx, needed):
        rows = [simplex] + [ineqs[k] for k in sub]
        Mt = Matrix(rows)
        if Mt.rank() == target_rank:
            return True, [labels[k] for k in sub]
    return False, []


def is_product_matrix(P):
    """
    A nonnegative matrix P is product iff its support is rectangular AND it
    satisfies cycle balance. For 2x2, this reduces to det = 0. For general
    m x n, we test all 2x2 minors.
    """
    P = [[Rational(x) for x in row] for row in P]
    m = len(P)
    n = len(P[0])
    for i in range(m):
        for ip in range(i + 1, m):
            for j in range(n):
                for jp in range(j + 1, n):
                    if P[i][j] * P[ip][jp] != P[i][jp] * P[ip][j]:
                        return False
    return True
