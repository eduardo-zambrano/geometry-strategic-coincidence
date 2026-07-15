"""
Replicates the exact 2x2 classification of Proposition A.1 / Table 2 and
the worked examples in Section 4.3 and Appendix B.

For each game in a hand-curated list, computes:
  - payoff differences d1, d2, e1, e2
  - the four interaction determinants D_(i,j)
  - the four three-cell candidate vertices via Cramer's rule
  - whether each candidate is a feasible non-product CE vertex
  - whether CE = conv(NE) by direct vertex enumeration

Reproduces the conclusions of Examples 4.5, 4.6, 4.7 (main text) and B.1, B.2,
B.3 (appendix), as well as the symmetric coordination game A=B=[[2,0],[0,2]]
(which has CE strictly containing conv(NE), per Example B.2).
"""
from sympy import Rational
from ce_polytope import ce_vertices_2x2, is_product, equals_conv_NE_2x2


def D22(d1, d2, e1, e2): return d2 * e2 - d1 * e2 - e1 * d2
def D11(d1, d2, e1, e2): return d1 * e1 - d2 * e1 - e2 * d1
def D12(d1, d2, e1, e2): return d2 * e1 - d2 * e2 - d1 * e1
def D21(d1, d2, e1, e2): return d1 * e2 - d2 * e2 - e1 * d1


def analyze(name, A, B):
    print(f"\n--- {name} ---")
    print(f"  A = {A}")
    print(f"  B = {B}")
    A = [[Rational(x) for x in row] for row in A]
    B = [[Rational(x) for x in row] for row in B]
    d1 = A[0][0] - A[1][0]
    d2 = A[0][1] - A[1][1]
    e1 = B[0][0] - B[0][1]
    e2 = B[1][0] - B[1][1]
    print(f"  Payoff differences: d=({d1},{d2}), e=({e1},{e2})")
    print(f"  Interaction determinants:")
    print(f"    D_(2,2) = {D22(d1,d2,e1,e2)}")
    print(f"    D_(1,1) = {D11(d1,d2,e1,e2)}")
    print(f"    D_(1,2) = {D12(d1,d2,e1,e2)}")
    print(f"    D_(2,1) = {D21(d1,d2,e1,e2)}")
    verts = ce_vertices_2x2(A, B)
    print(f"  CE polytope: {len(verts)} vertices")
    for v in sorted(verts):
        prod = is_product(v)
        marker = "" if prod else "  <-- non-product"
        print(f"    {v}  product={prod}{marker}")
    eq = equals_conv_NE_2x2(A, B)
    print(f"  CE = conv(NE): {eq}")
    return eq, verts


def main():
    print("=" * 70)
    print("2x2 classification: paper Examples 4.5, 4.6, 4.7 and Appendix B")
    print("=" * 70)

    # Example 4.5 (paper): a coordination game with strict inclusion
    eq, verts = analyze("Example 4.5 (coordination): A=[[0,2],[1,0]], B=[[0,1],[2,0]]",
                        [[0, 2], [1, 0]], [[0, 1], [2, 0]])
    assert not eq
    assert any(not is_product(v) for v in verts)

    # Example 4.6: Matching Pennies — CE = conv(NE)
    eq, verts = analyze("Example 4.6 (Matching Pennies): A=[[1,-1],[-1,1]], B=-A",
                        [[1, -1], [-1, 1]], [[-1, 1], [1, -1]])
    assert eq
    assert len(verts) == 1
    assert verts == {(Rational(1, 4),) * 4}

    # Example 4.7: Prisoner's Dilemma — CE = conv(NE), singleton
    eq, verts = analyze("Example 4.7 (Prisoner's Dilemma): A=[[2,0],[3,1]], B=A^T",
                        [[2, 0], [3, 1]], [[2, 3], [0, 1]])
    assert eq
    assert verts == {(0, 0, 0, 1)}

    # Example B.1: complete indifference — CE = conv(NE) = full simplex
    eq, verts = analyze("Example B.1 (complete indifference): A=B=0",
                        [[0, 0], [0, 0]], [[0, 0], [0, 0]])
    assert eq
    assert len(verts) == 4

    # Example B.2: symmetric coordination — CE strictly contains conv(NE)
    eq, verts = analyze("Example B.2 (symmetric coordination): A=B=[[2,0],[0,2]]",
                        [[2, 0], [0, 2]], [[2, 0], [0, 2]])
    assert not eq

    # Example B.3: degenerate non-CI/non-CS game with strategic coincidence
    eq, verts = analyze("Example B.3 (degenerate, neither CI nor CS): "
                        "A=[[1,3],[4,2]], B=[[2,1],[3,4]]",
                        [[1, 3], [4, 2]], [[2, 1], [3, 4]])
    assert eq
    assert verts == {(Rational(1, 8), Rational(3, 8),
                      Rational(1, 8), Rational(3, 8))}

    # Battle of the Sexes (Figure 1)
    eq, verts = analyze("Battle of the Sexes (Figure 1): A=[[2,0],[0,1]], B=[[1,0],[0,2]]",
                        [[2, 0], [0, 1]], [[1, 0], [0, 2]])
    assert not eq
    assert len(verts) == 5  # three NE + two non-product vertices

    print("\n" + "=" * 70)
    print("All worked examples reproduce the paper's stated conclusions.")
    print("=" * 70)


if __name__ == "__main__":
    main()
