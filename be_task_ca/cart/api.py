from uuid import UUID

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ..container import Container
from .application.usecases import AddItemToCartUseCase, GetCartUseCase
from .domain.exceptions import InsufficientStockError, InvalidCartOperationError
from .schema import CartResponse

cart_router = APIRouter()


class AddItemToCartRequest(BaseModel):
    item_id: UUID
    quantity: int


@cart_router.post("/{user_id}/cart", response_model=CartResponse)
@inject
async def add_item_to_cart(
    user_id: str,
    cart_request: AddItemToCartRequest,
    usecase: AddItemToCartUseCase = Depends(
        Provide[Container.add_item_to_cart_usecase]
    ),
):
    try:
        cart = usecase.execute(
            user_id=UUID(user_id),
            item_id=cart_request.item_id,
            quantity=cart_request.quantity,
        )
        return CartResponse.from_domain(cart)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user ID")
    except (InsufficientStockError, InvalidCartOperationError) as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error") from e


@cart_router.get("/{user_id}/cart", response_model=CartResponse)
@inject
async def list_cart(
    user_id: str, usecase: GetCartUseCase = Depends(Provide[Container.get_cart_usecase])
):
    try:
        cart = usecase.execute(UUID(user_id))
        return CartResponse.from_domain(cart)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user ID")
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error") from e
