import pytest

from repository.order_repository import JsonOrderRepository
from repository.sample_repository import JsonSampleRepository


@pytest.fixture
def sample_repo(tmp_path):
    return JsonSampleRepository(tmp_path / "samples.json")


@pytest.fixture
def order_repo(tmp_path):
    return JsonOrderRepository(tmp_path / "orders.json")
