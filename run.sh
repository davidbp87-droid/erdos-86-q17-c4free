#!/bin/sh
set -e
cd "$(dirname "$0")"
nice -n 10 python3 verify.py certificates/q17_682259.spin 682259
nice -n 10 python3 verify.py certificates/lift_q17_674688.spin 674688
cc -O3 -o verify2 verify2.c
nice -n 10 ./verify2 certificates/q17_682259.spin 682259
echo "ALL PASS"
