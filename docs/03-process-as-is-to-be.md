# 03 · Process maps

## As-is: promising and re-planning today
```mermaid
flowchart LR
  A1[PM asks: can release ship by date X] --> A2[Planner opens spreadsheet]
  A2 --> A3[Apply standard lead time]
  A3 --> A4[Ask shift lead about load]
  A4 --> A5[Email purchasing about glass]
  A5 --> A6[Guess date and add buffer]
  A6 --> A7[Date promised to customer]
  A7 --> A8{Exception happens}
  A8 -- IGU late, rush, breakdown --> A9[Planner re-plans by hand 1-2 h]
  A9 --> A10[Some PMs not informed]
  A10 --> A11[Customer learns about delay late]
```

## To-be: capacity-aware promise and exception handling
```mermaid
flowchart LR
  B1[Release approved] --> B2[Check IGU arrival date]
  B2 --> B3[Finite capacity check per station]
  B3 --> B4{Loadable by requested day}
  B4 -- Yes --> B5[Propose Tue or Fri loading day]
  B4 -- No --> B6[Show earliest day and limiting factor]
  B6 --> B7[Planner and PM agree: later date, rush, split]
  B5 --> B8[Date confirmed]
  B7 --> B8
  B8 --> B9{Exception entered}
  B9 -- IGU delay, rush, breakdown, remake --> B10[Re-plan, started work frozen]
  B10 --> B11[List of moved releases with reason code]
  B11 --> B12[PMs of late releases notified]
```

## Release status
```mermaid
stateDiagram-v2
  [*] --> Planned
  Planned --> InProduction: first operation starts
  InProduction --> WaitingForGlass: frames ready, IGU not arrived
  WaitingForGlass --> InProduction: IGU received
  InProduction --> ReadyToLoad: QC passed
  ReadyToLoad --> Loaded: container day
  Loaded --> [*]
```
