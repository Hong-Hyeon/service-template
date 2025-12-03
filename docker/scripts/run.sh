#!/bin/bash
# 개발 환경 실행 스크립트

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."

echo "🚀 Starting development environment..."

docker-compose up --build -d

echo "✅ Services started!"
echo ""
echo "📍 Endpoints:"
echo "   - API:      http://localhost:8000"
echo "   - Docs:     http://localhost:8000/docs"
echo "   - GraphQL:  http://localhost:8000/graphql"
echo "   - gRPC:     localhost:50051"
echo ""
echo "📋 To view logs: docker-compose logs -f app"
echo "📋 To stop: ./scripts/cleanup.sh"

