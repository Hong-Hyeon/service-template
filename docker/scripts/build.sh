#!/bin/bash
# 빌드 스크립트

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."

IMAGE_NAME="${IMAGE_NAME:-service-template}"
IMAGE_TAG="${IMAGE_TAG:-latest}"

echo "🔨 Building Docker image: ${IMAGE_NAME}:${IMAGE_TAG}"

docker build \
    -t "${IMAGE_NAME}:${IMAGE_TAG}" \
    -f Dockerfile \
    ..

echo "✅ Build complete: ${IMAGE_NAME}:${IMAGE_TAG}"

