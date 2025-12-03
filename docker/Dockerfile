# ===================
# Stage 1: Builder
# ===================
FROM python:3.11-slim as builder

WORKDIR /app

# uv 설치
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# 시스템 의존성
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# 의존성 파일 복사
COPY app/pyproject.toml .

# uv로 의존성 설치
RUN uv venv /opt/venv
ENV VIRTUAL_ENV=/opt/venv
ENV PATH="/opt/venv/bin:$PATH"

RUN uv pip install --no-cache -r pyproject.toml

# ===================
# Stage 2: Runtime
# ===================
FROM python:3.11-slim as runtime

WORKDIR /app

# 비root 사용자 생성
RUN groupadd -r appgroup && useradd -r -g appgroup appuser

# 런타임 의존성
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Builder에서 가상환경 복사
COPY --from=builder /opt/venv /opt/venv

# 애플리케이션 코드 복사
COPY --chown=appuser:appgroup app/src ./src

# PATH 설정
ENV VIRTUAL_ENV=/opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# 사용자 전환
USER appuser

# 환경 변수
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app

# 헬스체크
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/api/v1/health/live || exit 1

# 포트
EXPOSE 8000 50051

# 실행
CMD ["python", "-m", "src.main"]
