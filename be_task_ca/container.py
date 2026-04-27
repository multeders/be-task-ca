from dependency_injector import containers, providers

from .in_memory_storage import InMemoryStorage
from .user.infrastructure.repositories import InMemoryUserRepository
from .user.application.usecases import CreateUserUseCase
from .item.infrastructure.repositories import InMemoryItemRepository
from .item.application.usecases import (
    CreateItemUseCase,
    GetAllItemsUseCase,
)
from .cart.infrastructure.repositories import (
    InMemoryCartRepository,
)
from .in_memory_inventory import InMemoryInventoryPort
from .cart.application.usecases import (
    AddItemToCartUseCase,
    GetCartUseCase,
)


class Container(containers.DeclarativeContainer):
    """Dependency injection container for the application."""

    storage = providers.Singleton(InMemoryStorage)

    # User module
    user_repository = providers.Factory(InMemoryUserRepository, storage=storage)

    create_user_usecase = providers.Factory(
        CreateUserUseCase, user_repo=user_repository
    )

    # Item module
    item_repository = providers.Factory(InMemoryItemRepository, storage=storage)

    create_item_usecase = providers.Factory(
        CreateItemUseCase, item_repo=item_repository
    )

    get_all_items_usecase = providers.Factory(
        GetAllItemsUseCase, item_repo=item_repository
    )

    # Cart module
    cart_repository = providers.Factory(InMemoryCartRepository, storage=storage)

    inventory_port = providers.Factory(InMemoryInventoryPort, storage=storage)

    add_item_to_cart_usecase = providers.Factory(
        AddItemToCartUseCase, cart_repo=cart_repository, inventory=inventory_port
    )

    get_cart_usecase = providers.Factory(GetCartUseCase, cart_repo=cart_repository)
