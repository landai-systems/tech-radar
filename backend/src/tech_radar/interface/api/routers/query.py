from __future__ import annotations

from fastapi import APIRouter, Depends

from tech_radar.interface.api.dependencies import enforce_query_rate_limit, get_container
from tech_radar.interface.api.schemas import QueryRequest, QueryResponse, SourceExcerpt
from tech_radar.interface.composition_root import Container

router = APIRouter(prefix="/query", tags=["query"], dependencies=[Depends(enforce_query_rate_limit)])


@router.post("", response_model=QueryResponse)
async def ask_query(request: QueryRequest, container: Container = Depends(get_container)) -> QueryResponse:
    answer_query = container.build_answer_query()
    result = await answer_query.run(request.question)
    return QueryResponse(
        answer=result.answer,
        sources=[
            SourceExcerpt(
                paper_id=str(s.paper_id),
                excerpt=s.text[:500],
                score=s.score,
                title=s.metadata.get("title"),
                url=s.metadata.get("url"),
            )
            for s in result.sources
        ],
    )
