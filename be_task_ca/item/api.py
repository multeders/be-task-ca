from fastapi import APIRouter, HTTPException, Depends
from dependency_injector.wiring import inject, Provide

from ..container import Container
from .application.usecases import (
    CreateItemUseCase,
    GetAllItemsUseCase,
)
from .domain.exceptions import InvalidItemDataError
from .schema import (
    CreateItemRequest,
    CreateItemResponse,
    GetItemResponse,
    AllItemsResponse,
)

item_router = APIRouter()


@item_router.post("/", response_model=CreateItemResponse)
@inject
async def create_item(
    item_request: CreateItemRequest,
    usecase: CreateItemUseCase = Depends(Provide[Container.create_item_usecase]),
):
    try:
        item = usecase.execute(
            name=item_request.name,
            description=item_request.description or "",
            price=item_request.price,
            stock_quantity=item_request.quantity,
        )
        return CreateItemResponse.from_domain(item)
    except InvalidItemDataError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error") from e


@item_router.get("/", response_model=AllItemsResponse)
@inject
async def get_all_items(
    usecase: GetAllItemsUseCase = Depends(Provide[Container.get_all_items_usecase]),
):
    try:
        items = usecase.execute()
        return AllItemsResponse(
            items=[GetItemResponse.from_domain(item) for item in items]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error") from e
