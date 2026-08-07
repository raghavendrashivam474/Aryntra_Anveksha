from __future__ import annotations
import pytest
from sqlalchemy.orm import Session
from backend.domain.patient import Patient
from backend.repositories.patient_repository import PatientRepository
from backend.core.exceptions import ResourceNotFoundError

def make_patient(**overrides) -> Patient:
    defaults = {"id": "pat_test_001", "full_name": "Jane Smith", "age": 34, "gender": "female"}
    defaults.update(overrides)
    return Patient(**defaults)

class TestPatientRepositorySave:
    def test_save_inserts_new_patient(self, db_session: Session):
        repo   = PatientRepository(db_session)
        saved  = repo.save(make_patient())
        assert saved.id == "pat_test_001"
        assert saved.full_name == "Jane Smith"

    def test_save_updates_existing_patient(self, db_session: Session):
        repo = PatientRepository(db_session)
        repo.save(make_patient())
        saved = repo.save(make_patient(full_name="Jane Updated"))
        assert saved.full_name == "Jane Updated"

    def test_save_returns_domain_entity(self, db_session: Session):
        repo  = PatientRepository(db_session)
        saved = repo.save(make_patient())
        assert isinstance(saved, Patient)

class TestPatientRepositoryGetById:
    def test_get_existing_patient(self, db_session: Session):
        repo = PatientRepository(db_session)
        repo.save(make_patient())
        retrieved = repo.get_by_id("pat_test_001")
        assert retrieved.full_name == "Jane Smith"

    def test_get_nonexistent_raises(self, db_session: Session):
        repo = PatientRepository(db_session)
        with pytest.raises(ResourceNotFoundError):
            repo.get_by_id("does_not_exist")

    def test_get_returns_domain_entity(self, db_session: Session):
        repo = PatientRepository(db_session)
        repo.save(make_patient())
        assert isinstance(repo.get_by_id("pat_test_001"), Patient)

class TestPatientRepositoryGetAll:
    def test_get_all_empty(self, db_session: Session):
        assert PatientRepository(db_session).get_all() == []

    def test_get_all_returns_all_patients(self, db_session: Session):
        repo = PatientRepository(db_session)
        repo.save(make_patient(id="p1", full_name="Alice"))
        repo.save(make_patient(id="p2", full_name="Bob"))
        assert len(repo.get_all()) == 2

    def test_get_all_returns_domain_entities(self, db_session: Session):
        repo = PatientRepository(db_session)
        repo.save(make_patient())
        for p in repo.get_all():
            assert isinstance(p, Patient)

class TestPatientRepositoryExists:
    def test_exists_true(self, db_session: Session):
        repo = PatientRepository(db_session)
        repo.save(make_patient())
        assert repo.exists("pat_test_001") is True

    def test_exists_false(self, db_session: Session):
        assert PatientRepository(db_session).exists("does_not_exist") is False

class TestPatientRepositoryDelete:
    def test_delete_removes_patient(self, db_session: Session):
        repo = PatientRepository(db_session)
        repo.save(make_patient())
        repo.delete("pat_test_001")
        assert repo.exists("pat_test_001") is False

    def test_delete_nonexistent_raises(self, db_session: Session):
        repo = PatientRepository(db_session)
        with pytest.raises(ResourceNotFoundError):
            repo.delete("does_not_exist")
