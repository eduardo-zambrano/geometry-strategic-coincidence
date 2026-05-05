"""
Replicates Theorem 5.6 (Certificate-generic productness dichotomy) by
demonstrating each of the three alternatives on concrete certificates.

(i) Non-rectangular support: a 2x2 support-omitting-one-corner certificate
    yields a candidate vertex that is never product on its exact support.

(ii) Rectangular support, structurally rank-one-forcing: a 2x2 full-support
     certificate with both row IC equalities tight produces a Cramer solution
     that is product as a polynomial identity in (A, B). All four cross-minor
     polynomials Phi^{S,T}_{ii'jj'} vanish identically.

(iii) Rectangular support, generically non-product: the 3x3 certificate from
      Example 5.4 yields a Cramer solution with at least one nonzero
      cross-minor polynomial. The productness locus is a proper algebraic
      subset of payoff space.
"""
from sympy import symbols, Matrix, Rational, simplify, expand, factor


def case_i_demo():
    """
    Non-rectangular support: omit (2,2) in 2x2 game.
    Support S = {(1,1), (1,2), (2,1)}. Marginal supports I={1,2}, J={1,2}.
    But (2,2) is missing -> support hole -> never product.
    """
    print("\n" + "=" * 60)
    print("CASE (i): Non-rectangular support (omit (2,2) in 2x2)")
    print("=" * 60)
    d1, d2, e1, e2 = symbols('d1 d2 e1 e2')
    # Active system: simplex + row 1->2 + col 1->2, on coords (p11, p12, p21)
    M = Matrix([
        [1, 1, 1],
        [d1, d2, 0],
        [e1, 0, e2],
    ])
    Q = M.det()
    sol = M.solve(Matrix([1, 0, 0]))
    p11, p12, p21 = sol
    p22 = Rational(0)  # by support choice
    print(f"  det = {factor(Q)}")
    print(f"  Cramer solution: p11={p11}, p12={p12}, p21={p21}, p22={p22}")
    # Check: is the candidate ever product?
    # Product means p11*p22 = p12*p21. Here p22=0, so RHS = p12*p21.
    # Product iff p12*p21 = 0, i.e., one of them is zero. But for support
    # exactly S, all three of p11, p12, p21 are strictly positive. So
    # never product on exact support.
    cycle = simplify(p11 * p22 - p12 * p21)
    print(f"  cycle imbalance p11*p22 - p12*p21 = {cycle}")
    print(f"  This is zero iff d1*e1 = 0 (a degenerate condition); on support")
    print(f"  exactly S (i.e., p11,p12,p21 all > 0), it is never zero.")
    print(f"  -> Conclusion: case (i), candidate is never product on support S.")


def case_ii_demo():
    """
    Full support 2x2, both row IC equalities tight + col 1->2 tight.
    Show all cross-minor polynomials Phi vanish identically.
    """
    print("\n" + "=" * 60)
    print("CASE (ii): Rectangular support, structurally rank-one-forcing")
    print("=" * 60)
    d1, d2, e1, e2 = symbols('d1 d2 e1 e2')
    # Active system in 2x2 with both rows tight and one col tight
    # (mn-1 = 3 IC constraints for full support s=4)
    M = Matrix([
        [1, 1, 1, 1],         # simplex
        [d1, d2, 0, 0],       # row 1->2
        [0, 0, d1, d2],       # row 2->1 (note: -d1*p21 - d2*p22 = 0 iff d1*p21+d2*p22=0)
        [e1, 0, e2, 0],       # col 1->2
    ])
    Q = M.det()
    sol = M.solve(Matrix([1, 0, 0, 0]))
    p11, p12, p21, p22 = sol
    print(f"  det = {factor(Q)}")
    print(f"  Cramer solutions:")
    print(f"    p11 = {p11}")
    print(f"    p12 = {p12}")
    print(f"    p21 = {p21}")
    print(f"    p22 = {p22}")
    # Check the only relevant cross-minor for 2x2 rectangular: i=1,i'=2,j=1,j'=2
    # Phi = Q_{11} Q_{22} - Q_{12} Q_{21}, where Q_{ij} is the Cramer numerator
    # for cell (i,j). Since p_{ij} = Q_{ij}/Q, we equivalently check
    # whether p11*p22 - p12*p21 vanishes identically.
    cycle = expand(p11 * p22 - p12 * p21)
    cycle_simp = simplify(cycle)
    print(f"  cycle imbalance = {cycle_simp}")
    print(f"  -> Identically zero in (d1,d2,e1,e2): {cycle_simp == 0}")
    if cycle_simp == 0:
        print(f"  -> Conclusion: case (ii), this certificate is rank-one-forcing.")
    else:
        # Diagnostic if not zero
        print(f"  Factored: {factor(cycle_simp)}")


def case_iii_demo():
    """
    The 3x3 certificate from Example 5.4. Show that the cross-minor
    polynomial Phi is non-identically zero.
    """
    print("\n" + "=" * 60)
    print("CASE (iii): Rectangular support, generically non-product (3x3)")
    print("=" * 60)
    # Symbolic active system: support {(1,1),(1,2),(2,1),(2,2)} with tight
    # set T = {R 1->3, R 2->3, C 1->2}.
    # Within the rectangle, R 1->3 has coefficients (A11-A31, A12-A32) on
    # (p11, p12); R 2->3 has (A21-A31, A22-A32) on (p21, p22); C 1->2 has
    # (B11-B12, B21-B22) on (p11, p21). Using the actual numerical payoffs
    # of Example 5.4 yields the matrix below; we perturb symbolically to
    # show Phi is not identically zero.
    a, b, c, d, f, g = symbols('a b c d f g')
    # General active system with these 6 parameters, structurally matching
    # Example 5.4: row 1 contribution on (p11,p12) is (a, b); row 2 on
    # (p21,p22) is (c, d); col 1 on (p11,p21) is (f, g).
    M = Matrix([
        [1, 1, 1, 1],
        [a, b, 0, 0],
        [0, 0, c, d],
        [f, 0, g, 0],
    ])
    Q = M.det()
    sol = M.solve(Matrix([1, 0, 0, 0]))
    p11, p12, p21, p22 = sol
    cycle = simplify(expand(p11 * p22 - p12 * p21))
    print(f"  Cycle-imbalance polynomial in (a,b,c,d,f,g):")
    print(f"    {cycle}")
    print(f"  Identically zero? {cycle == 0}")
    # Substitute Example 5.4 values: a=1, b=-1, c=-3, d=1, f=1, g=-1
    val = cycle.subs([(a, 1), (b, -1), (c, -3), (d, 1), (f, 1), (g, -1)])
    print(f"  At Example 5.4 values (a,b,c,d,f,g)=(1,-1,-3,1,1,-1):  {val}")
    assert val == Rational(1, 18)
    print(f"  -> Equals 1/18, matches Example 5.4 cycle imbalance.")
    print(f"  -> Conclusion: case (iii), generically non-product.")


def main():
    case_i_demo()
    case_ii_demo()
    case_iii_demo()
    print("\n" + "=" * 60)
    print("Theorem 5.6 (certificate-generic dichotomy) demonstrated on")
    print("each of the three alternatives.")
    print("=" * 60)


if __name__ == "__main__":
    main()
