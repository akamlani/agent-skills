# Architecture Views
Show structure by zooming in one level at a time, following the C4 idea: **context → containers → components**, plus a **deployment** view for infrastructure. Draw only as deep as the reader needs; most documents need context and containers. Every box must also appear in the prose, and the reverse; label every arrow with what flows and how.

## 1. System context — who and what touches the system
One box for the system, surrounded by people and external systems.
```mermaid
flowchart LR
    customer([Customer])
    support([Support agent])
    subgraph sys[Order Platform]
        core[Order System]
    end
    pay[(Payment provider)]
    mail[Email service]
    customer -->|places orders: HTTPS| core
    support -->|manages refunds: HTTPS| core
    core -->|charges: REST| pay
    core -->|sends receipts: SMTP or API| mail
```

## 2. Containers — the runnable and deployable pieces
Applications, services, data stores, and queues inside the system, with their technology and how they communicate (sync or async, protocol).
```mermaid
flowchart TB
    web[Web app<br/>React]
    api[API service<br/>Python, FastAPI]
    worker[Worker<br/>Python]
    q[[Queue<br/>SQS]]
    db[(Postgres)]
    web -->|JSON over HTTPS| api
    api -->|SQL| db
    api -->|enqueue refund jobs| q
    q --> worker
    worker -->|SQL| db
```

## 3. Components — inside one container
Only when a container is complex enough that readers need its internal structure. Show the main modules, their single responsibility, and the dependencies between them, for one container at a time.
```mermaid
flowchart LR
    subgraph api[API service]
        routes[Routes] --> orders[Order service]
        orders --> repo[Order repository]
        orders --> pay[Payment client]
    end
    repo -->|SQL| db[(Postgres)]
    pay -->|REST| ext[Payment provider]
```

## 4. Deployment — where it runs
Environments, networks, regions, and the trust boundaries between them.
```mermaid
flowchart TB
    user([User]) -->|HTTPS| cdn[CDN]
    subgraph vpc[Private network]
        lb[Load balancer] --> app1[App instance 1]
        lb --> app2[App instance 2]
        app1 --> db[(Postgres primary)]
        app2 --> db
        db -. replicates .-> replica[(Read replica)]
    end
    cdn -->|HTTPS| lb
```

## Conventions
- Distinct shapes: people as stadium `([ ])`, stores as cylinders `[( )]`, queues as subroutines `[[ ]]`, external systems called out by name and, if helpful, a different shape or `subgraph`.
- Show trust boundaries with a `subgraph` (the private network above); crossing arrows are where security review looks first.
- Keep the same names for the same things across all four views.
- If a view needs more than ~12 nodes, split it by area or domain instead of shrinking.
- Replace the example names with the real system's names; never leave placeholder boxes.
