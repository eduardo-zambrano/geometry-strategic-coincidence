#!/bin/bash
# Run all replication scripts.
set -e
cd "$(dirname "$0")/scripts"

echo
echo "########################################################################"
echo "# 1. 576-game ordinal 2x2 enumeration (Section 7.1, Table 1)"
echo "########################################################################"
python3 verify_576_enumeration.py

echo
echo "########################################################################"
echo "# 2. 2x2 worked examples (Section 4.6, Appendix B)"
echo "########################################################################"
python3 verify_2x2_classification.py

echo
echo "########################################################################"
echo "# 3. 3x3 rectangular non-product CE vertex (Example 5.4, Appendix C)"
echo "########################################################################"
python3 verify_3x3_example.py

echo
echo "########################################################################"
echo "# 4. Certificate-generic dichotomy (Theorem 5.6)"
echo "########################################################################"
python3 verify_certificate_dichotomy.py

echo
echo "########################################################################"
echo "# 5. Pre-tightness counterexample (Section 6.1)"
echo "########################################################################"
python3 verify_pretightness_remark.py

echo
echo "All replication scripts completed successfully."
