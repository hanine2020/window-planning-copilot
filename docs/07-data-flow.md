# 07 · Data flows between modules

Generic module names. This is not a description of any real company's systems.

```mermaid
flowchart LR
  CRM[Sales and project management] -->|release, requested loading day| ORD[Orders and engineering]
  ORD -->|configuration, units, routing| PP[Production planning]
  PUR[Purchasing: IGU and profiles] -->|IGU arrival dates, delays| PP
  CAP[Capacity calendar: shifts, holidays, downtime] --> PP
  PP -->|operation sequence per station| SF[Shop floor: saw, welder, glazing line]
  SF -->|started, finished, rejected units| PP
  QA[Quality] -->|remake requests| PP
  PP -->|loading day per release| LOG[Logistics: container plan]
  PP -->|new dates and reason codes| CRM
```

## Data the planning module needs

| Entity | Key fields | Owner | Refresh |
|---|---|---|---|
| Release (`orders.csv`) | release_id, project, family, units, glazing, igu_eta_day, due_day, priority | Orders / PM | On change |
| Routing (`routing.csv`) | family, seq, station, min_per_unit | Engineering | Rarely |
| Station (`stations.csv`) | station, name, hours_per_day | Production | Weekly |
| Downtime | station, start, end | Shift lead | Real time |
| IGU delivery | release_id, eta | Purchasing | Daily |
| Plan output | release_id, planned_load_day, reason_code | Planning | After each event |

## Dependencies to watch
- A wrong routing time affects every release of that product family.
- An IGU delay affects glazing, QC and the container, but also **frees** glazing time for other releases.
- Started-work status from the shop floor is needed for the freeze rule (BR-06).
