#!/bin/bash

LOG_FILE="/var/log/etl_cron.log"

DATE=$(date +"%Y-%m-%d %H:%M:%S")
echo "[$DATE] Starting ETL process (from cron)..." >> "$LOG_FILE"

# Извлечение данных
echo "[$DATE] Running extract.py..." >> "$LOG_FILE"
python /app/scripts/extract.py >> "$LOG_FILE" 2>&1
EXTRACT_STATUS=$?

if [ $EXTRACT_STATUS -eq 0 ]; then
    echo "[$DATE] extract.py finished successfully." >> "$LOG_FILE"

    # Трансформация и загрузка данных
    echo "[$DATE] Running transform.py..." >> "$LOG_FILE"
    python /app/scripts/transform.py >> "$LOG_FILE" 2>&1
    TRANSFORM_STATUS=$?

    if [ $TRANSFORM_STATUS -eq 0 ]; then
        echo "[$DATE] transform.py finished successfully." >> "$LOG_FILE"
    else
        echo "[$DATE] transform.py failed with exit code $TRANSFORM_STATUS." >> "$LOG_FILE"
    fi
else
    echo "[$DATE] extract.py failed with exit code $EXTRACT_STATUS. Skipping transform.py." >> "$LOG_FILE"
fi

# Юнит-тесты и Линтинг
echo "[$DATE] Running unit tests with pytest..." >> "$LOG_FILE"
(cd /app && pytest tests/ >> "$LOG_FILE" 2>&1)
TEST_STATUS=$?
if [ $TEST_STATUS -eq 0 ]; then
    echo "[$DATE] All unit tests passed successfully." >> "$LOG_FILE"
else
    echo "[$DATE] Unit tests failed with exit code $TEST_STATUS." >> "$LOG_FILE"
fi

echo "[$DATE] Running linter (ruff) for code style check..." >> "$LOG_FILE"
(cd /app && ruff check scripts/ app/ >> "$LOG_FILE" 2>&1)
LINT_STATUS=$?
if [ $LINT_STATUS -eq 0 ]; then
    echo "[$DATE] Linter check passed successfully." >> "$LOG_FILE"
else
    echo "[$DATE] Linter check found issues with exit code $LINT_STATUS." >> "$LOG_FILE"
fi

echo "[$DATE] ETL process finished." >> "$LOG_FILE"

