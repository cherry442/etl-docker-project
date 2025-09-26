FROM python:3.9-slim-bullseye

RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    cron \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY sql/ /app/sql/

COPY scripts/ /app/scripts/

COPY app/ /app/app/

RUN chmod +x /app/scripts/*.sh
# 0 * * * * означает "в 0 минут каждого часа"
RUN (crontab -l 2>/dev/null; echo "0 * * * * /bin/bash /app/scripts/run_etl.sh >> /var/log/cron.log 2>&1") | crontab -

CMD ["cron", "-f"]
