# Evaluation

## Question
Can explicit administrative routing and evidence checks reduce misrouted or incomplete college service requests?

## Metrics
- Routing accuracy
- Missing-field recall
- Unknown-category abstention
- SLA-rule correctness
- Handoff completeness

## Falsification
- Incomplete requests route as complete.
- Unknown categories are confidently misrouted.
- Required fields are ignored.


## Routing-rule integrity

Ticket routing now uses the injected `ServiceCatalog` as the single source of truth rather than maintaining a second hard-coded rule table. Service definitions and the catalog mapping are immutable; category and required-field names are normalized case-insensitively, and duplicate normalized keys are rejected. Custom catalogs can be injected per ticket for institutional policy variants. The current catalog remains a static rules prototype; it is not connected to an authenticated student-information system or live institutional policy service.
