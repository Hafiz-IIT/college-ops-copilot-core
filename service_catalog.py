from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType


@dataclass(frozen=True)
class ServiceDefinition:
    category: str
    office: str
    required_fields: frozenset[str]
    sla_hours: int

    def __post_init__(self):
        if not isinstance(self.category, str) or not self.category.strip():
            raise ValueError("service category must be non-empty")
        if not isinstance(self.office, str) or not self.office.strip():
            raise ValueError("service office must be non-empty")
        if not isinstance(self.required_fields, frozenset) or any(
            not isinstance(field, str) or not field.strip() for field in self.required_fields
        ):
            raise ValueError("required_fields must be a frozenset of non-empty strings")
        if isinstance(self.sla_hours, bool) or not isinstance(self.sla_hours, int) or self.sla_hours < 1:
            raise ValueError("sla_hours must be a positive integer")
        normalized_fields = frozenset(field.strip().casefold() for field in self.required_fields)
        if len(normalized_fields) != len(self.required_fields):
            raise ValueError("required_fields contain duplicate normalized names")
        object.__setattr__(self, "category", self.category.strip().casefold())
        object.__setattr__(self, "office", self.office.strip())
        object.__setattr__(self, "required_fields", normalized_fields)


class ServiceCatalog:
    def __init__(self, services: list[ServiceDefinition]):
        if not isinstance(services, list):
            raise ValueError("services must be a list")
        normalized = {}
        for service in services:
            if not isinstance(service, ServiceDefinition):
                raise ValueError("each service must be a ServiceDefinition")
            if service.category in normalized:
                raise ValueError(f"duplicate service category: {service.category}")
            normalized[service.category] = service
        self._services = MappingProxyType(normalized)

    @property
    def services(self):
        return self._services

    def assess(self, category: str, fields: dict[str, str]) -> dict:
        if not isinstance(category, str) or not category.strip():
            return {"outcome": "ASK", "office": None, "missing": ["recognized category"], "sla_hours": None}
        if not isinstance(fields, dict):
            raise ValueError("fields must be a dictionary")
        normalized_fields = {}
        for key, value in fields.items():
            if not isinstance(key, str) or not key.strip() or not isinstance(value, str):
                raise ValueError("field names and values must be non-empty strings")
            normalized_key = key.strip().casefold()
            if normalized_key in normalized_fields:
                raise ValueError(f"duplicate normalized field name: {normalized_key}")
            normalized_fields[normalized_key] = value
        service = self._services.get(category.strip().casefold())
        if service is None:
            return {"outcome": "ASK", "office": None, "missing": ["recognized category"], "sla_hours": None}
        missing = sorted(
            field for field in service.required_fields
            if not isinstance(normalized_fields.get(field), str) or not normalized_fields[field].strip()
        )
        return {
            "outcome": "ASK" if missing else "ROUTE",
            "office": service.office,
            "missing": missing,
            "sla_hours": service.sla_hours,
        }


def default_catalog() -> ServiceCatalog:
    return ServiceCatalog([
        ServiceDefinition("fees", "accounts", frozenset({"student_id", "payment_reference"}), 24),
        ServiceDefinition("exam", "examinations", frozenset({"student_id", "course_code"}), 24),
        ServiceDefinition("certificate", "academic_office", frozenset({"student_id", "certificate_type"}), 72),
        ServiceDefinition("hostel", "hostel_office", frozenset({"student_id"}), 48),
    ])
