from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from service_catalog import ServiceCatalog, default_catalog


class Outcome(str, Enum):
    ASK = "ASK"
    ROUTE = "ROUTE"


@dataclass
class Ticket:
    ticket_id: str
    category: str
    fields: dict[str, str]
    events: list[str] = field(default_factory=list)
    catalog: ServiceCatalog = field(default_factory=default_catalog, repr=False, compare=False)

    def __post_init__(self):
        if not isinstance(self.ticket_id, str) or not self.ticket_id.strip():
            raise ValueError("ticket_id must be non-empty")
        if not isinstance(self.category, str) or not self.category.strip():
            raise ValueError("category must be non-empty")
        if not isinstance(self.fields, dict) or any(
            not isinstance(k, str) or not isinstance(v, str) for k, v in self.fields.items()
        ):
            raise ValueError("fields must map strings to strings")
        if not isinstance(self.events, list) or any(not isinstance(event, str) for event in self.events):
            raise ValueError("events must be a list of strings")
        if not isinstance(self.catalog, ServiceCatalog):
            raise TypeError("catalog must be a ServiceCatalog")
        # Keep caller-owned containers from mutating ticket state behind its
        # validation and idempotent event-recording logic.
        self.fields = dict(self.fields)
        self.events = list(self.events)

    def assess(self) -> dict:
        result = self.catalog.assess(self.category, self.fields)
        missing = result["missing"]
        event = ("missing:" + ",".join(missing)) if missing else ("routed:" + str(result["office"]))
        if not self.events or self.events[-1] != event:
            self.events.append(event)
        return {
            "outcome": Outcome(result["outcome"]).value,
            "missing": missing,
            "office": result["office"],
            "sla_hours": result["sla_hours"],
        }


if __name__ == "__main__":
    ticket = Ticket("T1", "exam", {"student_id": "S1", "course_code": "DSA"})
    print(ticket.assess())
