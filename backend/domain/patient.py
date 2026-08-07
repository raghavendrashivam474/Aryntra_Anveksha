"""
backend/domain/patient.py
--------------------------
Patient domain entity.

Represents an individual undergoing health screening.

Responsibilities:
    - Store identity and demographic information
    - Validate demographic fields on construction
    - Provide no medical logic

This is a pure Python dataclass. No ORM, no database I/O.
Persistence is the responsibility of the repository layer (BT-103).

Validation philosophy:
    Raise ValueError with a clear message on invalid construction.
    Never silently accept bad data into the domain.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional


def _utc_now() -> datetime:
    """Return the current UTC datetime. Isolated for testability."""
    return datetime.now(tz=timezone.utc)


@dataclass
class Patient:
    """
    A person undergoing health screening.

    Attributes:
        id:           Unique identifier. Caller-assigned (UUID string recommended).
        full_name:    Full legal name. Must be non-empty.
        age:          Age in years. Must be 0–150 inclusive.
        gender:       Gender identity. Must be a valid Gender enum value string.
        phone_number: Contact phone number. Optional. Basic format validated if provided.
        email:        Email address. Optional. Format validated if provided.
        created_at:   UTC timestamp of record creation.
        updated_at:   UTC timestamp of last modification.

    Example:
        patient = Patient(
            id="pat_001",
            full_name="Jane Smith",
            age=34,
            gender="female",
        )
    """

    id: str
    full_name: str
    age: int
    gender: str
    phone_number: Optional[str] = None
    email: Optional[str] = None
    created_at: datetime = field(default_factory=_utc_now)
    updated_at: datetime = field(default_factory=_utc_now)

    def __post_init__(self) -> None:
        """Validate all fields immediately after construction."""
        self._validate_id()
        self._validate_full_name()
        self._validate_age()
        self._validate_gender()
        self._validate_phone_number()
        self._validate_email()

    # ------------------------------------------------------------------
    # Validators
    # ------------------------------------------------------------------

    def _validate_id(self) -> None:
        if not isinstance(self.id, str) or not self.id.strip():
            raise ValueError("Patient.id must be a non-empty string.")

    def _validate_full_name(self) -> None:
        if not isinstance(self.full_name, str) or not self.full_name.strip():
            raise ValueError("Patient.full_name must be a non-empty string.")
        if len(self.full_name.strip()) > 200:
            raise ValueError(
                "Patient.full_name must not exceed 200 characters."
            )

    def _validate_age(self) -> None:
        if not isinstance(self.age, int) or isinstance(self.age, bool):
            raise ValueError("Patient.age must be an integer.")
        if not (0 <= self.age <= 150):
            raise ValueError(
                f"Patient.age must be between 0 and 150. Received: {self.age}"
            )

    def _validate_gender(self) -> None:
        from backend.domain.enums import Gender

        valid = {g.value for g in Gender}
        if self.gender not in valid:
            raise ValueError(
                f"Patient.gender must be one of {sorted(valid)}. "
                f"Received: '{self.gender}'"
            )

    def _validate_phone_number(self) -> None:
        if self.phone_number is None:
            return
        if not isinstance(self.phone_number, str) or not self.phone_number.strip():
            raise ValueError(
                "Patient.phone_number must be a non-empty string when provided."
            )
        # Accept digits, spaces, hyphens, parentheses, leading +
        pattern = r"^\+?[\d\s\-\(\)]{7,20}$"
        if not re.fullmatch(pattern, self.phone_number.strip()):
            raise ValueError(
                f"Patient.phone_number '{self.phone_number}' is not a "
                "recognised phone number format."
            )

    def _validate_email(self) -> None:
        if self.email is None:
            return
        if not isinstance(self.email, str) or not self.email.strip():
            raise ValueError(
                "Patient.email must be a non-empty string when provided."
            )
        pattern = r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
        if not re.fullmatch(pattern, self.email.strip()):
            raise ValueError(
                f"Patient.email '{self.email}' is not a valid email address."
            )

    # ------------------------------------------------------------------
    # Domain behaviour
    # ------------------------------------------------------------------

    def touch(self) -> None:
        """
        Update updated_at to the current UTC time.

        Call this whenever a field is mutated after construction.
        Domain entities are mutable — this method records the change.
        """
        object.__setattr__(self, "updated_at", _utc_now())

    def display_name(self) -> str:
        """Return the patient full name, stripped of surrounding whitespace."""
        return self.full_name.strip()

    def to_dict(self) -> dict:
        """
        Serialise to a plain dictionary.

        Datetimes are converted to ISO 8601 strings.
        This is used by the schema layer and for logging.
        """
        return {
            "id": self.id,
            "full_name": self.full_name,
            "age": self.age,
            "gender": self.gender,
            "phone_number": self.phone_number,
            "email": self.email,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    def __repr__(self) -> str:
        return (
            f"Patient(id={self.id!r}, full_name={self.full_name!r}, "
            f"age={self.age}, gender={self.gender!r})"
        )
