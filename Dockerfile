FROM python:3.11-slim-bookworm

# libgl1-mesa-glx удалён в Debian Trixie — используем libgl1
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    cmake \
    libgl1 \
    libglib2.0-0 \
    libgomp1 \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

COPY . .

ENV BOT_MODE=webhook
ENV DATA_ROOT=/data
ENV WEBAPP_HOST=0.0.0.0
ENV WEBAPP_PORT=8080

EXPOSE 8080

CMD ["python", "bot.py"]
