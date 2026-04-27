import pytest
from unittest.mock import Mock
from uuid import uuid4

from be_task_ca.user.domain.entities import User
from be_task_ca.item.domain.entities import Item
from be_task_ca.cart.domain.entities import Cart, CartItem


@pytest.fixture
def sample_user():
    """Create a sample user for testing."""
    return User(
        id=uuid4(),
        email="test@example.com",
        first_name="John",
        last_name="Doe",
        hashed_password="hashed_password",
        shipping_address="123 Main St",
    )


@pytest.fixture
def sample_item():
    """Create a sample item for testing."""
    return Item(
        id=uuid4(),
        name="Test Item",
        description="A test item",
        price=29.99,
        stock_quantity=100,
    )


@pytest.fixture
def sample_cart(sample_user, sample_item):
    """Create a sample cart for testing."""
    return Cart(
        user_id=sample_user.id, items=[CartItem(item_id=sample_item.id, quantity=2)]
    )


@pytest.fixture
def mock_user_repository():
    """Create a mock user repository."""
    return Mock()


@pytest.fixture
def mock_item_repository():
    """Create a mock item repository."""
    return Mock()


@pytest.fixture
def mock_cart_repository():
    """Create a mock cart repository."""
    return Mock()


@pytest.fixture
def mock_inventory():
    """Create a mock item service."""
    return Mock()
