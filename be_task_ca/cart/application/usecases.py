from uuid import UUID

from .ports import CartRepository, InventoryPort
from ..domain.entities import Cart, CartItem
from ..domain.exceptions import InsufficientStockError, InvalidCartOperationError


class AddItemToCartUseCase:
    def __init__(self, cart_repo: CartRepository, inventory: InventoryPort):
        self._cart_repo = cart_repo
        self._inventory = inventory

    def execute(self, user_id: UUID, item_id: UUID, quantity: int) -> Cart:
        if quantity <= 0:
            raise InvalidCartOperationError("Quantity must be positive")

        # Check if item exists and has sufficient stock
        if not self._inventory.has_available_stock(item_id, quantity):
            raise InsufficientStockError("Insufficient stock for this item")

        # Get or create cart
        cart = self._cart_repo.find_by_user_id(user_id)
        if not cart:
            cart = Cart(user_id=user_id, items=[])

        # Check if item already in cart
        existing_item = next(
            (item for item in cart.items if item.item_id == item_id), None
        )
        if existing_item:
            new_quantity = existing_item.quantity + quantity
            if not self._inventory.has_available_stock(item_id, new_quantity):
                raise InsufficientStockError("Insufficient stock for total quantity")
            existing_item.quantity = new_quantity
        else:
            cart.items.append(CartItem(item_id=item_id, quantity=quantity))

        self._cart_repo.save_cart(cart)
        return cart


class GetCartUseCase:
    def __init__(self, cart_repo: CartRepository):
        self._cart_repo = cart_repo

    def execute(self, user_id: UUID) -> Cart:
        cart = self._cart_repo.find_by_user_id(user_id)
        return cart or Cart(user_id=user_id, items=[])
