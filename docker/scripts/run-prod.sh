#!/bin/bash
# 프로덕션 환경 실행 스크립트

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."

echo "🚀 Starting production environment..."

docker-compose -f docker-compose.prod.yml up --build -d

echo "✅ Production services started!"

