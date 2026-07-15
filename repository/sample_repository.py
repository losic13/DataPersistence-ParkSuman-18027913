from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional

from model.sample import Sample
from repository import _json_store


class SampleRepository(ABC):
    """시료 데이터 접근 인터페이스. ConsoleMVC의 동일 인터페이스와 시그니처를 맞춰
    SampleOrderSystem에서 그대로 교체해 사용할 수 있도록 한다."""

    @abstractmethod
    def add(self, sample: Sample) -> None: ...

    @abstractmethod
    def get_by_id(self, sample_id: str) -> Optional[Sample]: ...

    @abstractmethod
    def get_all(self) -> list[Sample]: ...

    @abstractmethod
    def search_by_name(self, keyword: str) -> list[Sample]: ...

    @abstractmethod
    def update(self, sample: Sample) -> None: ...

    @abstractmethod
    def delete(self, sample_id: str) -> None: ...


class JsonSampleRepository(SampleRepository):
    """JSON 파일에 시료 데이터를 저장/조회하는 영속성 구현체.

    프로세스를 재시작해도 file_path에 저장된 내용을 그대로 불러온다."""

    def __init__(self, file_path: Path) -> None:
        self._file_path = file_path
        _json_store.ensure_file(self._file_path)

    def add(self, sample: Sample) -> None:
        samples = self._read_all()
        samples[sample.sample_id] = self._to_dict(sample)
        _json_store.write_json(self._file_path, samples)

    def get_by_id(self, sample_id: str) -> Optional[Sample]:
        data = self._read_all().get(sample_id)
        return self._from_dict(data) if data else None

    def get_all(self) -> list[Sample]:
        return [self._from_dict(data) for data in self._read_all().values()]

    def search_by_name(self, keyword: str) -> list[Sample]:
        keyword_lower = keyword.lower()
        return [s for s in self.get_all() if keyword_lower in s.name.lower()]

    def update(self, sample: Sample) -> None:
        self.add(sample)

    def delete(self, sample_id: str) -> None:
        samples = self._read_all()
        samples.pop(sample_id, None)
        _json_store.write_json(self._file_path, samples)

    def _read_all(self) -> dict:
        return _json_store.read_json(self._file_path)

    @staticmethod
    def _to_dict(sample: Sample) -> dict:
        return {
            "sample_id": sample.sample_id,
            "name": sample.name,
            "avg_production_time": sample.avg_production_time,
            "yield_rate": sample.yield_rate,
            "stock": sample.stock,
        }

    @staticmethod
    def _from_dict(data: dict) -> Sample:
        return Sample(**data)
