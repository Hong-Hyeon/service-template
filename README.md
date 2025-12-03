# Service Template

> FastAPI + gRPC + GraphQL 기반 마이크로서비스 템플릿

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green.svg)](https://fastapi.tiangolo.com)
[![gRPC](https://img.shields.io/badge/gRPC-1.60-orange.svg)](https://grpc.io)
[![GraphQL](https://img.shields.io/badge/GraphQL-Strawberry-pink.svg)](https://strawberry.rocks)
[![uv](https://img.shields.io/badge/uv-Package%20Manager-purple.svg)](https://github.com/astral-sh/uv)

## 📋 목차

- [개요](#개요)
- [기술 스택](#기술-스택)
- [프로젝트 구조](#프로젝트-구조)
- [빠른 시작](#빠른-시작)
- [개발](#개발)
- [API 문서](#api-문서)
- [테스트](#테스트)

## 🎯 개요

Commerce Platform의 마이크로서비스를 위한 템플릿 프로젝트입니다.

### 특징

- **클린 아키텍처**: Domain, Infrastructure, API 레이어 분리
- **멀티 프로토콜**: REST, GraphQL, gRPC 지원
- **이벤트 기반**: Kafka를 통한 비동기 통신
- **빠른 패키지 관리**: uv 사용 (pip 대비 10-100배 빠름)
- **프로덕션 레디**: 로깅, 모니터링, 에러 처리

## 🛠️ 기술 스택

| 카테고리 | 기술 |
|----------|------|
| Framework | FastAPI |
| API | REST, GraphQL (Strawberry), gRPC |
| Database | PostgreSQL + SQLAlchemy (async) |
| Cache | Redis |
| Messaging | Kafka |
| Package Manager | **uv** |
| Container | Docker |

## 📁 프로젝트 구조

```
service-template/
├── app/                          # 애플리케이션
│   ├── src/                      # 소스 코드
│   │   ├── api/                  # API 레이어
│   │   │   ├── dependencies/     # FastAPI 의존성
│   │   │   ├── routers/          # REST 라우터
│   │   │   └── graphql/          # GraphQL 스키마
│   │   ├── core/                 # 핵심 모듈
│   │   │   ├── config.py         # 설정
│   │   │   ├── logging.py        # 로깅
│   │   │   └── exceptions.py     # 예외
│   │   ├── middleware/           # 미들웨어
│   │   ├── models/               # 데이터 모델
│   │   │   ├── schemas/          # Pydantic
│   │   │   └── db/               # SQLAlchemy
│   │   ├── domain/               # 도메인 레이어
│   │   │   ├── entities/         # 도메인 엔티티
│   │   │   ├── services/         # 도메인 서비스
│   │   │   ├── events/           # 도메인 이벤트
│   │   │   └── interfaces/       # 인터페이스 (Ports)
│   │   ├── infrastructure/       # 인프라 레이어
│   │   │   ├── database/         # DB 연결, Repository
│   │   │   ├── cache/            # Redis
│   │   │   └── messaging/        # Kafka
│   │   ├── grpc/                 # gRPC
│   │   │   ├── server/           # gRPC 서버
│   │   │   └── clients/          # gRPC 클라이언트
│   │   └── main.py               # 진입점
│   ├── tests/                    # 테스트
│   └── pyproject.toml            # uv 의존성 설정
├── docker/                       # Docker 설정
│   ├── Dockerfile                # 프로덕션 빌드
│   ├── Dockerfile.dev            # 개발용 빌드
│   ├── docker-compose.yml        # 개발 환경
│   └── scripts/
├── protos/                       # Proto 파일
└── README.md
```

## 🚀 빠른 시작

### 사전 요구사항

- Docker & Docker Compose
- Python 3.11+ (로컬 개발 시)
- [uv](https://github.com/astral-sh/uv) (로컬 개발 시)

### uv 설치

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# pip로 설치
pip install uv
```

### Docker로 실행

```bash
# 개발 환경 시작
cd docker
./scripts/run.sh

# 또는 직접 실행
docker-compose up --build
```

### 로컬 개발

```bash
cd app

# uv로 가상환경 생성 및 의존성 설치
uv venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 의존성 설치
uv pip install -r pyproject.toml

# 개발 의존성 포함 설치
uv pip install -r pyproject.toml --all-extras

# 환경 변수 설정
cp ../env.example ../.env

# 실행
python -m src.main
```

### uv 주요 명령어

```bash
# 가상환경 생성
uv venv

# 의존성 설치 (pyproject.toml 기반)
uv pip install -r pyproject.toml

# 개발 의존성 포함
uv pip install -r pyproject.toml --all-extras

# 단일 패키지 설치
uv pip install fastapi

# Lock 파일 생성
uv pip compile pyproject.toml -o requirements.lock

# Lock 파일로 설치
uv pip sync requirements.lock

# 패키지 업그레이드
uv pip install --upgrade fastapi
```

## 🌐 API 문서

### 엔드포인트

| 프로토콜 | URL | 설명 |
|----------|-----|------|
| REST | http://localhost:8000/api/v1 | REST API |
| Swagger | http://localhost:8000/docs | API 문서 |
| GraphQL | http://localhost:8000/graphql | GraphQL Playground |
| gRPC | localhost:50051 | gRPC 서버 |

### REST API 예시

```bash
# 헬스 체크
curl http://localhost:8000/api/v1/health

# 엔티티 생성
curl -X POST http://localhost:8000/api/v1/examples \
  -H "Content-Type: application/json" \
  -d '{"name": "Test", "description": "Test description"}'

# 엔티티 조회
curl http://localhost:8000/api/v1/examples/{id}
```

### GraphQL 예시

```graphql
# Query
query {
  example(id: "uuid") {
    id
    name
    status
  }
}

# Mutation
mutation {
  createExample(input: {
    name: "Test"
    description: "Test description"
  }) {
    example {
      id
      name
    }
    errors
  }
}
```

## 🧪 테스트

```bash
cd app

# uv로 테스트 의존성 설치
uv pip install -r pyproject.toml --all-extras

# 전체 테스트
pytest

# 커버리지
pytest --cov=src --cov-report=html

# 특정 테스트
pytest tests/unit/
pytest tests/integration/
```

## 📝 새 서비스 생성 가이드

1. **이 템플릿 복사**
   ```bash
   cp -r service-template your-service-name
   ```

2. **설정 수정**
   - `app/pyproject.toml`의 `name` 변경
   - `env.example`의 `APP_NAME` 변경
   - `docker-compose.yml` 서비스명 변경

3. **도메인 모델 작성**
   - `domain/entities/` - 엔티티 정의
   - `domain/services/` - 비즈니스 로직
   - `domain/events/` - 이벤트 정의

4. **인프라 구현**
   - `infrastructure/database/repositories/` - Repository 구현
   - `models/db/` - SQLAlchemy 모델

5. **API 구현**
   - `api/routers/` - REST 엔드포인트
   - `api/graphql/` - GraphQL 스키마

6. **gRPC 구현** (필요 시)
   - `protos/` - Proto 파일 작성
   - `grpc/server/servicers/` - Servicer 구현

## 🔧 uv vs pip 성능 비교

| 작업 | pip | uv |
|------|-----|-----|
| 의존성 설치 | ~60초 | ~2초 |
| Lock 파일 생성 | ~30초 | ~1초 |
| 가상환경 생성 | ~5초 | ~0.1초 |

## 📚 참고 문서

- [Architecture Guide](../docs/architecture-guide.md)
- [Service Structure Guide](../docs/service-structure-guide.md)
- [API Design Guide](../docs/api-design-guide.md)
- [Coding Convention Guide](../docs/coding-convention-guide.md)
- [Design Patterns Guide](../docs/design-patterns-guide.md)
- [uv Documentation](https://github.com/astral-sh/uv)

---

**Built with ❤️ for Commerce Platform**
