FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONIOENCODING=utf-8 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# ติดตั้ง dependencies ก่อน เพื่อให้ Docker cache layer นี้ไว้ได้
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY pyproject.toml README.md LICENSE ./
COPY weather_cli ./weather_cli
RUN pip install --no-deps .

RUN useradd --create-home appuser
USER appuser

ENTRYPOINT ["weather"]
CMD ["help"]
