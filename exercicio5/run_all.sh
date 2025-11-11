#!/bin/sh
# Entrypoint to run all exercicio5 scripts sequentially inside the container

CORES=${CORES:-2}

echo "[run_all] Starting exercicio5 scripts (cores=${CORES})"

rc=0

echo "[run_all] 1) WordCount (DataFrame)"
python exercicio5/ex5_1_spark_wordcount.py --input exercicio5/data/test_input.txt --mode df --cores ${CORES} || rc=$?

echo "[run_all] 2) Log Analysis"
python exercicio5/ex5_2_spark_logs.py --input exercicio5/data/access_log.txt --cores ${CORES} || rc=$?

echo "[run_all] 3) Sales Analysis"
python exercicio5/ex5_3_spark_sales.py --input exercicio5/data/sales.csv --query all || rc=$?

if [ "$rc" -ne 0 ]; then
    echo "[run_all] One or more scripts failed (exit code $rc)"
else
    echo "[run_all] All scripts finished successfully"
fi

exit $rc
