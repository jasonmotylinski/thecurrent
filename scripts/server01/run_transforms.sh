#!/bin/bash

cd /home/jason/code/thecurrent
source /home/jason/code/thecurrent/venv/bin/activate

echo "$(date -Is) transform.py start"
python transform.py
rc=$?
echo "$(date -Is) transform.py end rc=$rc"
exit $rc
