"""
GraphQL 스키마

Strawberry를 사용한 GraphQL 스키마 정의입니다.
"""

import strawberry
from strawberry.fastapi import GraphQLRouter

from .queries import Query
from .mutations import Mutation


# GraphQL 스키마
schema = strawberry.Schema(
    query=Query,
    mutation=Mutation,
)


def get_graphql_router() -> GraphQLRouter:
    """GraphQL 라우터 생성"""
    return GraphQLRouter(
        schema,
        path="/graphql",
    )

