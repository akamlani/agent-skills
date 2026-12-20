# Diagram Types
What belongs in each type and when to reach for it. Examples use invented names; replace them with the real ones. Types covered: sequence, flowchart, state, ER, class, data flow, swimlane, hierarchy, mind map, timeline, Gantt, quadrant, user journey, git graph.

## Sequence — ordered interactions
Use for request flows, protocols, and anything where order and who-calls-whom matter. Show participants left to right in the order they first appear, and include at least one unhappy path (timeout, rejection, retry).
```mermaid
sequenceDiagram
    participant C as Client
    participant A as API
    participant P as Payment provider
    C->>A: POST /orders
    A->>P: charge(amount)
    alt charge succeeds
        P-->>A: 200 charge_id
        A-->>C: 201 order confirmed
    else provider timeout
        P--xA: timeout
        A-->>C: 202 pending, retry queued
    end
```

## Flowchart — steps and decisions
Use for processes and branching logic (approval rules, error handling, algorithms). Diamonds for decisions with every branch labeled; one start and clear ends.
```mermaid
flowchart TD
    start([Refund requested]) --> paid{Order paid?}
    paid -- no --> reject[Reject request]
    paid -- yes --> window{Within 30 days?}
    window -- yes --> approve[Issue refund]
    window -- no --> review[Manual review]
```

## State — lifecycle
Use for entities with a lifecycle (orders, jobs, subscriptions, connections). Label transitions with the event that triggers them; make end states explicit. A state diagram that shows impossible transitions is as useful as one showing the valid ones — check for them.
```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Paid: payment_succeeded
    Pending --> Cancelled: timeout
    Paid --> Refunded: refund_issued
    Paid --> [*]
    Refunded --> [*]
    Cancelled --> [*]
```

## ER — data model
Use for entities, keys, and relationships. Show cardinality and the few attributes that matter (keys and notable fields), not every column.
```mermaid
erDiagram
    CUSTOMER ||--o{ ORDER : places
    ORDER ||--|{ LINE_ITEM : contains
    PRODUCT ||--o{ LINE_ITEM : "appears in"
    CUSTOMER {
        string id PK
        string email
    }
    ORDER {
        string id PK
        string customer_id FK
        string status
    }
```

## Class — code structure
Use sparingly, for a module's key types and how they relate (inheritance, composition). Skip it when a component or container view answers the question.
```mermaid
classDiagram
    class PaymentGateway {
        <<interface>>
        +charge(amount) Receipt
    }
    class StripeGateway
    class FakeGateway
    PaymentGateway <|.. StripeGateway
    PaymentGateway <|.. FakeGateway
```

## Data flow — how data moves and changes
Use flowchart syntax: sources, transformations, sinks, with the data shape or format on each arrow (events, files, tables). Mark where data crosses a trust or system boundary.

## Swimlane process — who does what, and the handoffs
Use for business and operational processes spanning roles or teams. One `subgraph` per lane, decisions as diamonds with every branch labeled; handoffs are the arrows that cross lanes.
```mermaid
flowchart LR
    subgraph customer[Customer]
        c1([Submit request])
        c4([Receive decision])
    end
    subgraph support[Support]
        s1[Review request] --> s2{Valid?}
    end
    subgraph finance[Finance]
        f1[Issue refund]
    end
    c1 --> s1
    s2 -- yes --> f1
    s2 -- no --> c4
    f1 --> c4
```

## Hierarchy / tree — ownership and breakdown
Use for reporting lines, ownership, or a breakdown into parts. Top-down, parent to child, ideally three levels or fewer. For file layouts a fenced plain-text tree is often clearer (see `formats-and-surfaces.md`).
```mermaid
flowchart TD
    ceo[CEO] --> cto[CTO]
    ceo --> cfo[CFO]
    cto --> eng[Engineering]
    cto --> data[Data]
```

## Mind map — ideas and themes
Use to break a topic into themes with no ordering or flow. Hierarchy comes from indentation, with one root. Keep node text short.
```mermaid
mindmap
  root((Platform))
    Reliability
      Retries
      Failover
    Security
      Auth
      Secrets
    Cost
```

## Timeline — milestones and history
Use for when things happened or will happen, without durations. Each line is a period, then its events, separated by colons.
```mermaid
timeline
    title Product history
    section Build
        2024 : Prototype : First pilot
    section Growth
        2025 : Public beta
        2026 : General availability
```

## Gantt — scheduled work with dependencies
Use for dated tasks, durations, and what waits on what. A task line is `Name :status, id, start, duration`; start can be `after <id>`. Keep colons out of task names.
```mermaid
gantt
    title Release plan
    dateFormat YYYY-MM-DD
    section Build
    Design :done, design, 2026-01-05, 7d
    Implement :active, impl, after design, 14d
    section Launch
    QA :crit, qa, after impl, 5d
    Release :milestone, rel, after qa, 1d
```

## Quadrant (2x2) — compare options on two axes
Use for prioritization and positioning. Both coordinates run 0 to 1; quadrant 1 is top right, then counterclockwise. Orient the axes so the top right is the best place to be. See `domain-recipes.md` for mapping High/Medium/Low scores.
```mermaid
quadrantChart
    title Effort vs impact
    x-axis Low effort --> High effort
    y-axis Low impact --> High impact
    quadrant-1 Major projects
    quadrant-2 Quick wins
    quadrant-3 Fill-ins
    quadrant-4 Time sinks
    Search upgrade: [0.7, 0.8]
    Dark mode: [0.2, 0.6]
    Legacy cleanup: [0.8, 0.2]
```

## User journey — what a person experiences
Use for the steps a person goes through and how they feel at each, scored 1 (bad) to 5 (good). A task line is `Name: score: actors`.
```mermaid
journey
    title Checkout
    section Browse
      Find item: 5: Customer
      Add to cart: 4: Customer
    section Pay
      Enter card details: 2: Customer
      Confirm order: 4: Customer, System
```

## Git graph — branches and releases
Use for branching strategies and release flow. Commands mirror git: `commit`, `branch`, `checkout`, `merge`.
```mermaid
gitGraph
    commit id: "init"
    branch feature
    commit id: "add-search"
    checkout main
    commit id: "hotfix"
    merge feature tag: "v1.1"
```

## Structure and deployment
Context, container, component, and deployment views are covered in `architecture-views.md`.
