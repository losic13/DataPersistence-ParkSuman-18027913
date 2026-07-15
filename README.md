# DataPersistence

반도체 시료 생산주문관리 시스템의 데이터 영속성 PoC.
JSON 파일에 시료(Sample)·주문(Order) 데이터를 저장/조회하고, 프로세스를 재시작해도 데이터가 유지되는지 검증하기 위한 목적으로 작성했다.

## 구조

```
model/
  sample.py         시료 엔티티
  order.py          주문 엔티티
  order_status.py   주문 상태 Enum
repository/
  _json_store.py          JSON 파일 read/write 공통 헬퍼
  sample_repository.py    SampleRepository 인터페이스 + JsonSampleRepository
  order_repository.py     OrderRepository 인터페이스 + JsonOrderRepository
main.py                    시료/주문 CRUD 콘솔 데모
data/                       실행 시 생성되는 JSON 저장 파일 (git 추적 제외)
tests/                      pytest 테스트 (CRUD + 재시작 후 영속성 검증)
```

`SampleRepository`/`OrderRepository`는 `ConsoleMVC` 저장소의 동일 인터페이스와 시그니처를 맞췄다.
(`delete` 메서드만 CRUD 완성을 위해 추가) `SampleOrderSystem`에서 인메모리 구현 대신
이 저장소의 `JsonSampleRepository`/`JsonOrderRepository`로 그대로 교체해 사용할 수 있다.

## 실행

```
python main.py
```

## 테스트

```
python -m pytest -v
```
