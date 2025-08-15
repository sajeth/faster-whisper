FROM ubuntu:25.10

WORKDIR /app

RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    python3-dev \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip3 install --break-system-packages -r requirements.txt

COPY . .
COPY ./audio /app/audio

CMD ["gunicorn", "--bind", "0.0.0.0:10300", "--workers", "1", "app:app"]