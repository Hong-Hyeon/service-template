#!/bin/bash
# 정리 스크립트

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."

echo "🧹 Cleaning up..."

docker-compose down -v --remove-orphans

echo "✅ Cleanup complete!"

