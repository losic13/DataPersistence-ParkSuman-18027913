import sys
import uuid
from pathlib import Path

from model.order import Order
from model.sample import Sample
from repository.order_repository import JsonOrderRepository
from repository.sample_repository import JsonSampleRepository

DATA_DIR = Path(__file__).parent / "data"
SAMPLE_FILE = DATA_DIR / "samples.json"
ORDER_FILE = DATA_DIR / "orders.json"


def _use_utf8_console() -> None:
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stdin.reconfigure(encoding="utf-8")


def _register_sample(repo: JsonSampleRepository) -> None:
    sample_id = input("시료 ID > ").strip()
    name = input("이름 > ").strip()
    avg_time = float(input("평균 생산시간(분) > ").strip())
    yield_rate = float(input("수율(0~1) > ").strip())
    stock_input = input("초기 재고 (기본 0) > ").strip()
    stock = int(stock_input) if stock_input else 0

    repo.add(Sample(sample_id, name, avg_time, yield_rate, stock))
    print(f"등록 완료: {sample_id}")


def _list_samples(repo: JsonSampleRepository) -> None:
    samples = repo.get_all()
    if not samples:
        print("등록된 시료가 없습니다.")
        return
    for s in samples:
        print(f"{s.sample_id} | {s.name} | 평균생산시간 {s.avg_production_time} | 수율 {s.yield_rate} | 재고 {s.stock}")


def _delete_sample(repo: JsonSampleRepository) -> None:
    sample_id = input("삭제할 시료 ID > ").strip()
    repo.delete(sample_id)
    print(f"삭제 완료: {sample_id}")


def _register_order(order_repo: JsonOrderRepository, sample_repo: JsonSampleRepository) -> None:
    sample_id = input("시료 ID > ").strip()
    if sample_repo.get_by_id(sample_id) is None:
        print(f"오류: 등록되지 않은 시료 ID입니다: {sample_id}")
        return

    customer_name = input("고객명 > ").strip()
    quantity = int(input("주문 수량 > ").strip())
    order_id = f"ORD-{uuid.uuid4().hex[:8].upper()}"

    order_repo.add(Order(order_id, sample_id, customer_name, quantity))
    print(f"등록 완료: {order_id}")


def _list_orders(repo: JsonOrderRepository) -> None:
    orders = repo.get_all()
    if not orders:
        print("등록된 주문이 없습니다.")
        return
    for o in orders:
        print(f"{o.order_id} | {o.sample_id} | {o.customer_name} | {o.quantity}ea | {o.status.value}")


def _delete_order(repo: JsonOrderRepository) -> None:
    order_id = input("삭제할 주문번호 > ").strip()
    repo.delete(order_id)
    print(f"삭제 완료: {order_id}")


def _print_menu() -> None:
    print("\n[1] 시료 등록  [2] 시료 목록  [3] 시료 삭제")
    print("[4] 주문 등록  [5] 주문 목록  [6] 주문 삭제")
    print("[0] 종료")


def main() -> None:
    _use_utf8_console()

    sample_repo = JsonSampleRepository(SAMPLE_FILE)
    order_repo = JsonOrderRepository(ORDER_FILE)

    print("=" * 60)
    print(" DataPersistence PoC - JSON 파일 기반 CRUD 데모")
    print(f" 시료 데이터: {SAMPLE_FILE}")
    print(f" 주문 데이터: {ORDER_FILE}")
    print("=" * 60)

    while True:
        _print_menu()
        choice = input("선택 > ").strip()
        try:
            if choice == "1":
                _register_sample(sample_repo)
            elif choice == "2":
                _list_samples(sample_repo)
            elif choice == "3":
                _delete_sample(sample_repo)
            elif choice == "4":
                _register_order(order_repo, sample_repo)
            elif choice == "5":
                _list_orders(order_repo)
            elif choice == "6":
                _delete_order(order_repo)
            elif choice == "0":
                print("종료합니다. 데이터는 JSON 파일에 저장되어 다음 실행 시에도 유지됩니다.")
                break
            else:
                print("잘못된 입력입니다.")
        except ValueError as e:
            print(f"오류: {e}")


if __name__ == "__main__":
    main()
