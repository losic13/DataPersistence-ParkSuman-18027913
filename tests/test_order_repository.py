from datetime import datetime

from model.order import Order
from model.order_status import OrderStatus
from repository.order_repository import JsonOrderRepository


def make_order(order_id="ORD-1", status=OrderStatus.RESERVED):
    return Order(order_id=order_id, sample_id="S-001", customer_name="고객A", quantity=10, status=status)


def test_add_and_get_by_id_returns_stored_order(order_repo):
    order_repo.add(make_order())
    result = order_repo.get_by_id("ORD-1")
    assert result.order_id == "ORD-1"
    assert result.sample_id == "S-001"
    assert result.customer_name == "고객A"
    assert result.quantity == 10
    assert result.status is OrderStatus.RESERVED


def test_get_by_id_returns_none_when_missing(order_repo):
    assert order_repo.get_by_id("UNKNOWN") is None


def test_get_by_status_filters_matching_orders_only(order_repo):
    order_repo.add(make_order("ORD-1", OrderStatus.RESERVED))
    order_repo.add(make_order("ORD-2", OrderStatus.CONFIRMED))
    order_repo.add(make_order("ORD-3", OrderStatus.RESERVED))

    reserved_ids = [o.order_id for o in order_repo.get_by_status(OrderStatus.RESERVED)]
    assert reserved_ids == ["ORD-1", "ORD-3"]


def test_update_changes_stored_order_status(order_repo):
    order = make_order()
    order_repo.add(order)
    order.status = OrderStatus.CONFIRMED
    order_repo.update(order)
    assert order_repo.get_by_id("ORD-1").status is OrderStatus.CONFIRMED


def test_delete_removes_entry(order_repo):
    order_repo.add(make_order())
    order_repo.delete("ORD-1")
    assert order_repo.get_by_id("ORD-1") is None


def test_created_at_round_trips_through_json_as_datetime(order_repo):
    order_repo.add(make_order())
    result = order_repo.get_by_id("ORD-1")
    assert isinstance(result.created_at, datetime)


def test_data_persists_across_repository_instances(tmp_path):
    file_path = tmp_path / "orders.json"
    JsonOrderRepository(file_path).add(make_order())

    reopened = JsonOrderRepository(file_path)
    result = reopened.get_by_id("ORD-1")
    assert result is not None
    assert result.status is OrderStatus.RESERVED
