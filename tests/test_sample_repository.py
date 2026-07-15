import json

from model.sample import Sample
from repository.sample_repository import JsonSampleRepository


def make_sample(sample_id="S-001", name="실리콘웨이퍼", stock=100):
    return Sample(sample_id=sample_id, name=name, avg_production_time=0.5, yield_rate=0.9, stock=stock)


def test_add_and_get_by_id_returns_stored_sample(sample_repo):
    sample_repo.add(make_sample())
    assert sample_repo.get_by_id("S-001") == make_sample()


def test_get_by_id_returns_none_when_missing(sample_repo):
    assert sample_repo.get_by_id("UNKNOWN") is None


def test_get_all_returns_every_registered_sample(sample_repo):
    sample_repo.add(make_sample("S-001"))
    sample_repo.add(make_sample("S-002"))
    assert {s.sample_id for s in sample_repo.get_all()} == {"S-001", "S-002"}


def test_search_by_name_matches_case_insensitive_substring(sample_repo):
    sample_repo.add(make_sample("S-001", name="Silicon Wafer"))
    sample_repo.add(make_sample("S-002", name="GaN Epitaxial"))
    result = sample_repo.search_by_name("silicon")
    assert [s.sample_id for s in result] == ["S-001"]


def test_update_overwrites_existing_entry(sample_repo):
    sample_repo.add(make_sample(stock=100))
    sample_repo.update(make_sample(stock=50))
    assert sample_repo.get_by_id("S-001").stock == 50


def test_delete_removes_entry(sample_repo):
    sample_repo.add(make_sample())
    sample_repo.delete("S-001")
    assert sample_repo.get_by_id("S-001") is None


def test_delete_missing_id_does_not_raise(sample_repo):
    sample_repo.delete("UNKNOWN")


def test_data_persists_across_repository_instances(tmp_path):
    file_path = tmp_path / "samples.json"
    JsonSampleRepository(file_path).add(make_sample())

    reopened = JsonSampleRepository(file_path)
    assert reopened.get_by_id("S-001") == make_sample()


def test_json_file_stores_human_readable_data(sample_repo, tmp_path):
    sample_repo.add(make_sample())
    data = json.loads((tmp_path / "samples.json").read_text(encoding="utf-8"))
    assert data["S-001"]["name"] == "실리콘웨이퍼"
