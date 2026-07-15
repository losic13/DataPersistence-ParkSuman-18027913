# CLAUDE.md

이 문서는 이 저장소에서 작업을 이어갈 에이전트(또는 사람)를 위한 컨텍스트 요약이다.

## 과제 배경

가상 반도체 회사 "S-Semi"의 **반도체 시료 생산주문관리 시스템** 개인과제(mincoding, Sonnet/Effort:Medium 지정)의 일부다.
과제는 5개의 개별 GitHub 저장소로 나뉘어 제출된다.

| 저장소 | 역할 | 상태 |
|---|---|---|
| ConsoleMVC | PoC1 — MVC 스켈레톤 (Model/Controller/View 구조와 역할 분리) | 완료 (테스트 31개 + 리팩토링 + CLAUDE.md 반영) |
| **DataPersistence** (이 저장소) | PoC1 — 데이터 영속성 처리 (JSON 파일, CRUD) | 진행 중 |
| DataMonitor | PoC1 — 저장된 데이터를 콘솔에서 실시간 조회하는 관리자 도구 | 미착수 |
| DummyDataGenerator | PoC1 — 테스트용 더미 데이터 생성 후 DB 적재 | 미착수 |
| SampleOrderSystem | 미션2 — 위 요소를 모두 결합한 최종 시스템 | 미착수 |

**중요:** 사용자 지시로 "다른 저장소는 건드리지 말 것"이 반복적으로 있었다. 별도 지시가 없는 한 이 저장소(DataPersistence) 범위 내에서만 작업한다.

과제 원본 명세: https://pro.mincoding.co.kr/public/upload/nzzlbz2baj.pdf

## 이 저장소(DataPersistence)의 범위

**포함:** Sample/Order 도메인 모델(ConsoleMVC와 동일 필드), JSON 파일 기반 Repository 구현(CRUD: add/get_by_id/get_all/search_by_name(or get_by_status)/update/delete), 파일 재실행 후 데이터 유지 검증, 시료/주문 CRUD 콘솔 데모(main.py).

**의도적으로 제외:** 승인/거절/생산/출고 등 비즈니스 로직(→ ConsoleMVC/SampleOrderSystem 몫), 모니터링 화면(→ DataMonitor 몫), 더미데이터 생성기(→ DummyDataGenerator 몫). 이 저장소는 순수하게 "영속성 메커니즘이 동작하는가"만 증명하면 된다.

### ConsoleMVC와의 관계

`SampleRepository`/`OrderRepository` 인터페이스는 ConsoleMVC의 동일 인터페이스와 시그니처를 맞췄다 (CRUD 완성을 위해 `delete` 메서드만 추가).
**나중에 SampleOrderSystem에서 ConsoleMVC의 `InMemorySampleRepository`/`InMemoryOrderRepository` 대신 이 저장소의 `JsonSampleRepository`/`JsonOrderRepository`로 그대로 교체 가능하도록 설계한 것**이 핵심 설계 의도다. 이 부분을 변경할 때는 ConsoleMVC 쪽 인터페이스와의 시그니처 일치 여부를 함께 확인할 것.

## 구조

```
model/
  sample.py         Sample 데이터클래스 (sample_id, name, avg_production_time, yield_rate, stock)
  order.py          Order 데이터클래스 (order_id, sample_id, customer_name, quantity, status, created_at)
  order_status.py   OrderStatus Enum (RESERVED/REJECTED/PRODUCING/CONFIRMED/RELEASE)
repository/
  _json_store.py           JSON 파일 read/write 공통 헬퍼 (ensure_file/read_json/write_json).
                            두 Repository가 파일 I/O 로직을 중복 구현하지 않도록 분리했다.
  sample_repository.py     SampleRepository(ABC) + JsonSampleRepository
  order_repository.py      OrderRepository(ABC) + JsonOrderRepository
                            (Enum은 .value 문자열로, datetime은 isoformat 문자열로 직렬화)
main.py                    시료/주문 등록·조회·삭제 콘솔 데모 + Windows UTF-8 콘솔 강제 설정
                            data/samples.json, data/orders.json에 저장 (data/ 디렉터리는 gitignore 대상)
tests/
  conftest.py                     tmp_path 기반 sample_repo/order_repo fixture
  test_sample_repository.py       CRUD, 검색, 재시작 후 영속성, JSON 파일 사람이 읽을 수 있는 형태인지 검증
  test_order_repository.py        CRUD, 상태 필터, datetime round-trip, 재시작 후 영속성 검증
pyproject.toml             pytest 설정 (pythonpath=["."])
requirements-dev.txt       pytest
```

## 지금까지의 작업 흐름

1. 빈 원격 저장소에 로컬 git init 후 origin 연결
2. 사용자가 JSON 파일 방식 선택 (SQLite 대안도 제시했으나 미채택)
3. model/repository/main.py/tests 구현, JSON read/write 공통 로직은 `_json_store.py`로 분리(중복 방지)
4. pytest 16개 작성 (repository별 CRUD + 검색/필터 + 재시작 후 영속성 검증 포함) → 전부 통과 확인
5. main.py 실제 실행으로 "등록 → 종료 → 재실행 → 목록 조회 시 데이터 유지" 시나리오 수동 검증 완료
6. (커밋/push는 이 문서 작성 시점 기준 진행 예정 — 아래 "실행/검증" 이후 커밋 여부는 git log로 재확인할 것)

## 실행 / 검증 방법

```bash
python main.py                 # CRUD 데모 실행 (data/*.json에 저장됨)
python -m pytest -v             # 테스트 실행 (16개, 전부 통과해야 함)
```

Windows 콘솔 codepage(CP949) 한글 깨짐 이슈는 ConsoleMVC와 동일하게 `main.py`의 `sys.stdout/stdin.reconfigure(encoding="utf-8")`로 처리했다.

## 다음에 이어서 할 만한 작업 (미확정, 사용자 지시 필요)

- DataMonitor, DummyDataGenerator, SampleOrderSystem 저장소 착수
- SampleOrderSystem에서 이 저장소의 JsonSampleRepository/JsonOrderRepository를 실제로 가져다 쓰는 통합 작업 (그때 별도 패키징/배포 방식 결정 필요 — 현재는 각 저장소가 완전히 독립적인 코드베이스임)
