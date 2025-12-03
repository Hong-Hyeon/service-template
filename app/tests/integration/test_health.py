"""
헬스 체크 통합 테스트
"""

import pytest
from httpx import AsyncClient


class TestHealthEndpoints:
    """헬스 체크 엔드포인트 테스트"""

    @pytest.mark.asyncio
    async def test_liveness(self, client: AsyncClient):
        """Liveness probe 테스트"""
        response = await client.get("/api/v1/health/live")

        assert response.status_code == 200
        assert response.json()["status"] == "ok"

    @pytest.mark.asyncio
    async def test_readiness(self, client: AsyncClient):
        """Readiness probe 테스트"""
        response = await client.get("/api/v1/health/ready")

        assert response.status_code == 200
        # DB 연결이 없는 테스트 환경에서는 에러일 수 있음

