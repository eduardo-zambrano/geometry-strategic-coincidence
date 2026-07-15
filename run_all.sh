#!/bin/bash
# Run all replication scripts.
set -e
cd "$(dirname "$0")/scripts"

echo
echo "########################################################################"
echo "# 1. 576-game ordinal 2x2 enumeration + Prop A.1 cross-check"
echo "#    (Section 8.1, Table 1, Proposition A.1 / Table 2)"
echo "########################################################################"
python3 verify_576_enumeration.py

echo
echo "########################################################################"
echo "# 2. 2x2 worked examples (Section 4.3, Appendix B, Proposition A.1)"
echo "########################################################################"
python3 verify_2x2_classification.py

echo
echo "########################################################################"
echo "# 3. Universal 2x3 realization (Theorem 5.1, Corollary 5.2, Example 5.3)"
echo "########################################################################"
python3 verify_2x3_universal.py

echo
echo "########################################################################"
echo "# 4. 3x3 rectangular non-product CE vertex (Example 6.4, Prop 6.5)"
echo "########################################################################"
python3 verify_3x3_example.py

echo
echo "########################################################################"
echo "# 5. Certificate dichotomy (Theorem 6.2)"
echo "########################################################################"
python3 verify_certificate_dichotomy.py

echo
echo "########################################################################"
echo "# 6. Pre-tightness counterexample (Example 7.1, Section 7.4)"
echo "########################################################################"
python3 verify_pretightness_remark.py

echo
echo "All replication scripts completed successfully."
