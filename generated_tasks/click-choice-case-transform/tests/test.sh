#!/bin/bash
set -u
mkdir -p /logs/verifier

if ! pytest /app/tests/test_arguments.py -q; then
    echo "Regression tests failed"
    echo 0 > /logs/verifier/reward.txt
    exit 0
fi

if pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA; then
    echo 1 > /logs/verifier/reward.txt
else
    echo 0 > /logs/verifier/reward.txt
fi
