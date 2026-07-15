"""
Replicates Example 7.1 and the counterexample of Section 7.4 ("Relation
to pre-tight games"): the game A = B = [[1, 0], [0, 0]] is strategically coincident
(CE = conv(NE)) but NOT pre-tight in the sense of Viossat (2006). This
example appears as Example 7.1 and in Section 7.4, and motivates the
discussion in Remark 7.4 ("Why we do not subsume strategic coincidence under
pre-tightness").

This shows that strategic coincidence does not imply pre-tightness.
"""
from sympy import Rational
from ce_polytope import ce_vertices_2x2, is_product, equals_conv_NE_2x2


def main():
    A = [[1, 0], [0, 0]]
    B = [[1, 0], [0, 0]]

    print("=" * 60)
    print("Example 7.1 / Section 7.4 counterexample: A = B = [[1,0],[0,0]]")
    print("=" * 60)

    # 1. Compute CE polytope
    verts = ce_vertices_2x2(A, B)
    print(f"\nCE vertices ({len(verts)}):")
    for v in sorted(verts):
        print(f"  {v}  product={is_product(v)}")

    # 2. CE = conv(NE)?
    eq = equals_conv_NE_2x2(A, B)
    print(f"\nCE = conv(NE): {eq}")
    assert eq

    # 3. Check pre-tightness fails: at mu = (1,0,0,0), action 2 is coherent
    #    (used in CE (0,0,0,1)) but the IC functional for player 1 deviation
    #    1 -> 2 evaluates to mu(1,1)*(A11-A21) + mu(1,2)*(A12-A22) = 1*(1-0) + 0*(0-0) = 1.
    #    Since this is nonzero, pre-tightness fails.
    mu = (Rational(1), Rational(0), Rational(0), Rational(0))
    A_r = [[Rational(x) for x in row] for row in A]
    ic_value = mu[0] * (A_r[0][0] - A_r[1][0]) + mu[1] * (A_r[0][1] - A_r[1][1])
    print(f"\nAt mu = (1,0,0,0), player 1 IC for deviation 1->2:")
    print(f"  mu(1,1)*(A11-A21) + mu(1,2)*(A12-A22) = {ic_value}")
    print(f"  Pre-tightness requires this to equal 0; it equals {ic_value} != 0.")
    assert ic_value != 0

    # 4. Equivalent diagnosis via Viossat's relative-interior characterization:
    #    a game is pre-tight iff some Nash equilibrium lies in the relative
    #    interior of the CE polytope. Here CE is the segment from (1,0,0,0)
    #    to (0,0,0,1). Its relative interior is {(p, 0, 0, 1-p) : 0 < p < 1}.
    #    For such a point to be a NE, it must be a product distribution:
    #    p*(1-p) = 0, requiring p = 0 or p = 1. So no NE in rel-int.
    print("\nViossat (Theorem 7.3, 2006): pre-tight iff some NE in rel-int(CE).")
    print("  CE = segment from (1,0,0,0) to (0,0,0,1).")
    print("  Rel-int = {(p,0,0,1-p) : 0 < p < 1}.")
    print("  None of these is a product distribution (would need p(1-p)=0).")
    print("  -> No NE in rel-int; game is NOT pre-tight.")

    print("\nConclusion: CE = conv(NE) holds, but pre-tightness does NOT.")
    print("Strategic coincidence does not imply pre-tightness.")


if __name__ == "__main__":
    main()
