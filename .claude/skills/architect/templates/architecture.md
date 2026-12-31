# Architecture: <application>

## Overview and diagram
```mermaid
flowchart LR
  user([User]) -->|what flows| app[Component]
  app -.->|planned| new[Not built yet]
  classDef planned stroke-dasharray: 5 5
  class new planned
```
## Components
| Component | Responsibility | Technology | ADR |
|---|---|---|---|
## Data flow and trust boundaries
## Environments and deployment
## Security, performance, scaling
## Risks
