from uuid import uuid4

from be_task_ca.cart.domain.entities import Cart, CartItem
from be_task_ca.cart.infrastructure.repositories import InMemoryCartRepository
from be_task_ca.in_memory_storage import InMemoryStorage
from be_task_ca.item.domain.entities import Item
from be_task_ca.item.infrastructure.repositories import InMemoryItemRepository
from be_task_ca.user.domain.entities import User
from be_task_ca.user.infrastructure.repositories import InMemoryUserRepository


class TestInMemoryStorageIntegration:
    def test_user_create_and_retrieve(self):
        storage = InMemoryStorage()
        repo = InMemoryUserRepository(storage)
        user = User(
            id=uuid4(),
            email="test@example.com",
            first_name="John",
            last_name="Doe",
            hashed_password="hashed_password",
            shipping_address="123 Main St",
        )

        repo.save(user)

        assert repo.find_by_email("test@example.com") == user

    def test_item_create_retrieve_and_list(self):
        storage = InMemoryStorage()
        repo = InMemoryItemRepository(storage)
        item = Item(
            id=uuid4(),
            name="Test Item",
            description="A test item",
            price=29.99,
            stock_quantity=100,
        )

        repo.save(item)

        retrieved = repo.find_by_id(item.id)
        assert retrieved is not None
        assert retrieved.name == "Test Item"
        assert retrieved.price == 29.99
        assert retrieved.stock_quantity == 100
        assert repo.find_all() == [item]

    def test_cart_operations_multiple_items(self):
        storage = InMemoryStorage()
        repo = InMemoryCartRepository(storage)
        user_id = uuid4()
        item_id1 = uuid4()
        item_id2 = uuid4()

        repo.save_cart(
            Cart(
                user_id=user_id,
                items=[
                    CartItem(item_id=item_id1, quantity=2),
                    CartItem(item_id=item_id2, quantity=3),
                ],
            )
        )

        cart = repo.find_by_user_id(user_id)

        assert cart is not None
        quantities = {item.item_id: item.quantity for item in cart.items}
        assert quantities == {item_id1: 2, item_id2: 3}

    def test_cart_save_replaces_existing_items(self):
        storage = InMemoryStorage()
        repo = InMemoryCartRepository(storage)
        user_id = uuid4()
        first_item_id = uuid4()
        second_item_id = uuid4()
        repo.save_cart(
            Cart(
                user_id=user_id,
                items=[CartItem(item_id=first_item_id, quantity=1)],
            )
        )

        repo.save_cart(
            Cart(
                user_id=user_id,
                items=[CartItem(item_id=second_item_id, quantity=5)],
            )
        )

        cart = repo.find_by_user_id(user_id)
        assert cart is not None
        assert cart.items == [CartItem(item_id=second_item_id, quantity=5)]
