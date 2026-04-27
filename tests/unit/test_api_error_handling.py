import asyncio
from unittest.mock import Mock
from uuid import uuid4

import pytest
from fastapi import HTTPException

from be_task_ca.cart.api import AddItemToCartRequest, add_item_to_cart, list_cart
from be_task_ca.item.api import create_item, get_all_items
from be_task_ca.item.schema import CreateItemRequest
from be_task_ca.user.api import create_user
from be_task_ca.user.schema import CreateUserRequest


def run_async(coro):
    return asyncio.run(coro)


def assert_internal_server_error(exc_info):
    assert exc_info.value.status_code == 500
    assert exc_info.value.detail == "Internal server error"


def test_create_user_maps_unexpected_errors_to_500():
    usecase = Mock()
    usecase.execute.side_effect = RuntimeError("storage unavailable")

    with pytest.raises(HTTPException) as exc_info:
        run_async(
            create_user(
                CreateUserRequest(
                    first_name="John",
                    last_name="Doe",
                    email="john@example.com",
                    password="secret",
                    shipping_address=None,
                ),
                usecase=usecase,
            )
        )

    assert_internal_server_error(exc_info)


def test_create_item_maps_unexpected_errors_to_500():
    usecase = Mock()
    usecase.execute.side_effect = RuntimeError("storage unavailable")

    with pytest.raises(HTTPException) as exc_info:
        run_async(
            create_item(
                CreateItemRequest(
                    name="Book",
                    description="A book",
                    price=10.0,
                    quantity=1,
                ),
                usecase=usecase,
            )
        )

    assert_internal_server_error(exc_info)


def test_get_all_items_maps_unexpected_errors_to_500():
    usecase = Mock()
    usecase.execute.side_effect = RuntimeError("storage unavailable")

    with pytest.raises(HTTPException) as exc_info:
        run_async(get_all_items(usecase=usecase))

    assert_internal_server_error(exc_info)


def test_add_item_to_cart_maps_unexpected_errors_to_500():
    usecase = Mock()
    usecase.execute.side_effect = RuntimeError("inventory unavailable")

    with pytest.raises(HTTPException) as exc_info:
        run_async(
            add_item_to_cart(
                str(uuid4()),
                AddItemToCartRequest(item_id=uuid4(), quantity=1),
                usecase=usecase,
            )
        )

    assert_internal_server_error(exc_info)


def test_list_cart_maps_unexpected_errors_to_500():
    usecase = Mock()
    usecase.execute.side_effect = RuntimeError("storage unavailable")

    with pytest.raises(HTTPException) as exc_info:
        run_async(list_cart(str(uuid4()), usecase=usecase))

    assert_internal_server_error(exc_info)
