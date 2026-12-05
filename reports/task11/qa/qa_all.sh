#!/bin/bash
# Task 11: re-run the earlier browser suites against /preview (Chromium only)
cd /home/claude
L=/home/claude/t11/qa; mkdir -p $L
python3 t7/var80.py > $L/var80.log 2>&1
python3 t8/varart.py > $L/varart.log 2>&1
python3 t6/variants.py > $L/variants.log 2>&1
curl -s -o /dev/null http://localhost:8774/ || (setsid nohup python3 -m http.server 8774 --directory /tmp/hgvar >/dev/null 2>&1 < /dev/null &)
sleep 1
python3 t11/qa11.py http://localhost:8772 /preview $L/qa11.json > $L/qa11.log 2>&1
python3 t11/qa11.py http://localhost:8773/HermitGuide-website /preview $L/qa11-pages.json > $L/qa11-pages.log 2>&1
python3 t6/qa6.py http://localhost:8772/preview $L/qa6.json > $L/qa6.log 2>&1
python3 t7/qa7.py > $L/qa7.log 2>&1; cp t7/qa7.json $L/ 2>/dev/null
python3 t7/qa71.py > $L/qa71.log 2>&1; cp t7/qa71.json $L/ 2>/dev/null
python3 t8/qa8.py /preview > $L/qa8.log 2>&1
python3 t8/widths8.py /preview > $L/widths8.log 2>&1
python3 t8/contrast8.py /preview > $L/contrast8.log 2>&1
python3 t91/qa91.py http://localhost:8772 /preview > $L/qa91.log 2>&1
python3 t91/contrast91.py /preview > $L/contrast91.log 2>&1
python3 t10/qa101.py http://localhost:8772 /preview $L/qa101.json > $L/qa101.log 2>&1
echo ALLDONE > $L/done
