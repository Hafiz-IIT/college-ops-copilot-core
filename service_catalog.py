from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ServiceDefinition:
    category: str
    office: str
    required_fields: frozenset[str]
    sla_hours: int

    def __post_init__(self) -> None:
        if not isinstance(self.category, str) or not self.category.strip():
            raise ValueError("category must be a non-empty string")
        if not isinstance(self.office, str) or not self.office.strip():
            raise ValueError("office must be a non-empty string")
        if not isinstance(self.required_fields, frozenset) or any(
            not isinstance(field, str) or not field.strip()
            for field in self.required_fields
        ):
            raise ValueError("required_fields must be a frozenset of non-empty strings")
        if isinstance(self.sla_hours, bool) or not isinstance(self.sla_hours, int) or self.sla_hours <= 0:
            raise ValueError("sla_hours must be a positive integer")


class ServiceCatalog:
    def __init__(self, services: list[ServiceDefinition]):
        if not isinstance(services, list):
            raise ValueError("services must be a list")
        normalized: dict[str, ServiceDefinition] = {}
        for service in services:
            if not isinstance(service, ServiceDefinition):
                raise TypeError("services must contain ServiceDefinition instances")
            key = service.category.strip().casefold()
            if key in normalized:
                raise ValueError(f"duplicate service category: {service.category}")
            normalized[key] = service
        self.services = normalized

    def assess(self, category: str, fields: dict[str, str]) -> dict:
        if not isinstance(category, str) or not isinstance(fields, dict):
            raise ValueError("category must be a string and fields must be a dictionary")
        service = self.services.get(category.strip().casefold())
        if service is None:
            return {
                "outcome": "ASK",
                "office": None,
                "missing": ["recognized category"],
                "sla_hours": None,
            }
        normalized_fields = {
            key.strip(): value.strip()
            for key, value in fields.items()
            if isinstance(key, str) and isinstance(value, str)
        }
        missing = sorted(
            field
            for field in service.required_fields
            if not normalized_fields.get(field)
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
