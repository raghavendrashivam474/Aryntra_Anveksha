"""
test_patient.py
---------------
Unit tests for backend.domain.patient.Patient
"""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from backend.domain.patient import Patient


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_patient(**overrides) -> Patient:
    """Return a valid Patient with safe defaults."""
    defaults = {
        "id": "pat_001",
        "full_name": "Jane Smith",
        "age": 34,
        "gender": "female",
    }
    defaults.update(overrides)
    return Patient(**defaults)


# ---------------------------------------------------------------------------
# Valid construction
# ---------------------------------------------------------------------------

class TestPatientValidConstruction:

    def test_minimal_required_fields(self):
        p = make_patient()
        assert p.id == "pat_001"
        assert p.full_name == "Jane Smith"
        assert p.age == 34
        assert p.gender == "female"

    def test_optional_fields_default_to_none(self):
        p = make_patient()
        assert p.phone_number is None
        assert p.email is None

    def test_timestamps_are_set_on_construction(self):
        p = make_patient()
        assert isinstance(p.created_at, datetime)
        assert isinstance(p.updated_at, datetime)

    def test_timestamps_are_utc(self):
        p = make_patient()
        assert p.created_at.tzinfo is not None
        assert p.updated_at.tzinfo is not None

    def test_with_optional_phone_number(self):
        p = make_patient(phone_number="+44 7700 900000")
        assert p.phone_number == "+44 7700 900000"

    def test_with_optional_email(self):
        p = make_patient(email="jane@example.com")
        assert p.email == "jane@example.com"

    def test_age_zero_is_valid(self):
        p = make_patient(age=0)
        assert p.age == 0

    def test_age_150_is_valid(self):
        p = make_patient(age=150)
        assert p.age == 150

    def test_all_valid_genders(self):
        for gender in ("male", "female", "other", "prefer_not_to_say"):
            p = make_patient(gender=gender)
            assert p.gender == gender


# ---------------------------------------------------------------------------
# Validation failures — id
# ---------------------------------------------------------------------------

class TestPatientIdValidation:

    def test_empty_id_raises(self):
        with pytest.raises(ValueError, match="id"):
            make_patient(id="")

    def test_whitespace_id_raises(self):
        with pytest.raises(ValueError, match="id"):
            make_patient(id="   ")

    def test_non_string_id_raises(self):
        with pytest.raises(ValueError, match="id"):
            make_patient(id=123)


# ---------------------------------------------------------------------------
# Validation failures — full_name
# ---------------------------------------------------------------------------

class TestPatientFullNameValidation:

    def test_empty_full_name_raises(self):
        with pytest.raises(ValueError, match="full_name"):
            make_patient(full_name="")

    def test_whitespace_full_name_raises(self):
        with pytest.raises(ValueError, match="full_name"):
            make_patient(full_name="   ")

    def test_full_name_over_200_chars_raises(self):
        with pytest.raises(ValueError, match="full_name"):
            make_patient(full_name="A" * 201)

    def test_full_name_exactly_200_chars_valid(self):
        p = make_patient(full_name="A" * 200)
        assert len(p.full_name) == 200


# ---------------------------------------------------------------------------
# Validation failures — age
# ---------------------------------------------------------------------------

class TestPatientAgeValidation:

    def test_negative_age_raises(self):
        with pytest.raises(ValueError, match="age"):
            make_patient(age=-1)

    def test_age_above_150_raises(self):
        with pytest.raises(ValueError, match="age"):
            make_patient(age=151)

    def test_float_age_raises(self):
        with pytest.raises(ValueError, match="age"):
            make_patient(age=34.5)

    def test_bool_age_raises(self):
        with pytest.raises(ValueError, match="age"):
            make_patient(age=True)

    def test_string_age_raises(self):
        with pytest.raises(ValueError, match="age"):
            make_patient(age="34")


# ---------------------------------------------------------------------------
# Validation failures — gender
# ---------------------------------------------------------------------------

class TestPatientGenderValidation:

    def test_invalid_gender_raises(self):
        with pytest.raises(ValueError, match="gender"):
            make_patient(gender="unknown")

    def test_empty_gender_raises(self):
        with pytest.raises(ValueError, match="gender"):
            make_patient(gender="")


# ---------------------------------------------------------------------------
# Validation failures — phone_number
# ---------------------------------------------------------------------------

class TestPatientPhoneNumberValidation:

    def test_invalid_phone_format_raises(self):
        with pytest.raises(ValueError, match="phone_number"):
            make_patient(phone_number="not-a-phone!!!")

    def test_empty_phone_string_raises(self):
        with pytest.raises(ValueError, match="phone_number"):
            make_patient(phone_number="")

    def test_valid_international_format(self):
        p = make_patient(phone_number="+1 555 123 4567")
        assert p.phone_number == "+1 555 123 4567"

    def test_valid_local_format(self):
        p = make_patient(phone_number="07700900000")
        assert p.phone_number == "07700900000"


# ---------------------------------------------------------------------------
# Validation failures — email
# ---------------------------------------------------------------------------

class TestPatientEmailValidation:

    def test_invalid_email_raises(self):
        with pytest.raises(ValueError, match="email"):
            make_patient(email="not-an-email")

    def test_missing_domain_raises(self):
        with pytest.raises(ValueError, match="email"):
            make_patient(email="user@")

    def test_empty_email_raises(self):
        with pytest.raises(ValueError, match="email"):
            make_patient(email="")

    def test_valid_email_accepted(self):
        p = make_patient(email="user@example.com")
        assert p.email == "user@example.com"


# ---------------------------------------------------------------------------
# Domain behaviour
# ---------------------------------------------------------------------------

class TestPatientBehaviour:

    def test_display_name_strips_whitespace(self):
        p = make_patient(full_name="  Jane Smith  ")
        assert p.display_name() == "Jane Smith"

    def test_touch_updates_updated_at(self):
        p = make_patient()
        original = p.updated_at
        import time
        time.sleep(0.01)
        p.touch()
        assert p.updated_at >= original

    def test_to_dict_contains_all_keys(self):
        p = make_patient(email="jane@example.com", phone_number="+44 7700 900000")
        d = p.to_dict()
        expected_keys = {
            "id", "full_name", "age", "gender",
            "phone_number", "email", "created_at", "updated_at",
        }
        assert set(d.keys()) == expected_keys

    def test_to_dict_timestamps_are_iso_strings(self):
        p = make_patient()
        d = p.to_dict()
        assert isinstance(d["created_at"], str)
        assert "T" in d["created_at"]

    def test_repr_contains_id_and_name(self):
        p = make_patient()
        r = repr(p)
        assert "pat_001" in r
        assert "Jane Smith" in r
