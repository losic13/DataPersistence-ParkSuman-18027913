from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path
from typing import Optional

from model.order import Order
from model.order_status import OrderStatus
from repository import _json_store


class OrderRepository(ABC):
    """주문 데이터 접근 인터페이스. ConsoleMVC의 동일 인터페이스와 시그니처를 맞춰
    SampleOrderSystem에서 그대로 교체해 사용할 수 있도록 한다."""

    @abstractmethod
    def add(self, order: Order) -> None: ...

    @abstractmethod
    def get_by_id(self, order_id: str) -> Optional[Order]: ...

    @abstractmethod
    def get_all(self) -> list[Order]: ...

    @abstractmethod
    def get_by_status(self, status: OrderStatus) -> list[Order]: ...

    @abstractmethod
    def update(self, order: Order) -> None: ...

    @abstractmethod
    def delete(self, order_id: str) -> None: ...


class JsonOrderRepository(OrderRepository):
    """JSON 파일에 주문 데이터를 저장/조회하는 영속성 구현체.

    프로세스를 재시작해도 file_path에 저장된 내용을 그대로 불러온다."""

    def __init__(self, file_path: Path) -> None:
        self._file_path = file_path
        _json_store.ensure_file(self._file_path)

    def add(self, order: Order) -> None:
        orders = self._read_all()
        orders[order.order_id] = self._to_dict(order)
        _json_store.write_json(self._file_path, orders)

    def get_by_id(self, order_id: str) -> Optional[Order]:
        data = self._read_all().get(order_id)
        return self._from_dict(data) if data else None

    def get_all(self) -> list[Order]:
        return [self._from_dict(data) for data in self._read_all().values()]

    def get_by_status(self, status: OrderStatus) -> list[Order]:
        return [o for o in self.get_all() if o.status is status]

    def update(self, order: Order) -> None:
        self.add(order)

    def delete(self, order_id: str) -> None:
        orders = self._read_all()
        orders.pop(order_id, None)
        _json_store.write_json(self._file_path, orders)

    def _read_all(self) -> dict:
        return _json_store.read_json(self._file_path)

    @staticmethod
    def _to_dict(order: Order) -> dict:
        return {
            "order_id": order.order_id,
            "sample_id": order.sample_id,
            "customer_name": order.customer_name,
            "quantity": order.quantity,
            "status": order.status.value,
            "created_at": order.created_at.isoformat(),
        }

    @staticmethod
    def _from_dict(data: dict) -> Order:
        return Order(
            order_id=data["order_id"],
            sample_id=data["sample_id"],
            customer_name=data["customer_name"],
            quantity=data["quantity"],
            status=OrderStatus(data["status"]),
            created_at=datetime.fromisoformat(data["created_at"]),
        )
