# Domain Recipes
What to draw in common contexts. Each recipe names the minimum useful set, so you neither under-draw nor bury the reader. Pick the type from `diagram-types.md` and keep to one concern per diagram.

## Explaining a repository or codebase
Minimum set: a **component diagram** (packages/modules and their relationships) and a **data-flow or sequence diagram** tracing one real path through the system. Add a **directory tree** only when the layout itself is key to understanding (e.g. a monorepo with a non-obvious package structure); use a fenced plain-text tree if the layout is too deep or wide for a graph. Add a **lifecycle/stage diagram** when the component follows a recognizable staged pipeline that the data-flow diagram doesn't already make obvious. Every element must come from what you read in the code.
```mermaid
flowchart LR
    ingest[Ingest] --> index[Index] --> retrieve[Retrieve] --> rerank[Re-rank] --> generate[Generate]
```

## Agent and LLM workflows
Show the model, tools, memory, and control flow: who decides, what loops, and where a human approves. Distinguish a **supervisor** (one router delegating to workers and getting results back) from a **swarm** (peers handing off) from a fixed **workflow** (predetermined steps), because the arrows differ. Mark loops with a condition and a limit.
```mermaid
flowchart LR
    user([User]) --> sup[Supervisor LLM]
    sup -->|route| research[Research agent]
    sup -->|route| coder[Code agent]
    research -->|search| web[(Search tool)]
    coder -->|run| sandbox[(Code sandbox)]
    research --> sup
    coder --> sup
    sup -->|needs approval| human{{Human review}}
    human --> sup
    sup --> answer([Final answer])
```

## Data and ML pipelines
Sources → transforms → stores → consumers, with the data format or table on each arrow, the schedule or trigger on each stage, and the point where data crosses a trust or ownership boundary. For ML add training vs. serving paths and where the model and feature store sit.

## CI/CD and release flows
A left-to-right flowchart of stages (build, test, scan, deploy) with gates and the branch or trigger that starts each. Show the failure path (rollback, notify). A `gitGraph` is better for branching strategy, a flowchart for the pipeline.

## Business processes
A **swimlane** flowchart: one lane per role or team, decisions as diamonds with every branch labeled, handoffs as arrows crossing lanes. Handoffs are where delays and errors live, so make them visible.

## Plans and roadmaps
A **Gantt** for dated work with dependencies, a **timeline** for milestones and history without durations. Keep dates real or mark them tentative; don't invent precision.

## Organizations and hierarchies
A top-down tree for reporting lines or ownership; a **mind map** for breaking a topic into themes. Keep to three levels where possible.

## APIs and data models
A **sequence** diagram for the call flow (with an error path) and an **ER** diagram for the stored model. Name endpoints and entities exactly as in the code or spec.

## Prioritization and decision matrices
Use a **2x2 quadrant** with the two scored dimensions as axes. When scores are categorical (High/Medium/Low), map them to ordinal coordinates (High 0.85, Medium 0.5, Low 0.15) and nudge ties by ±0.05 so points don't overlap. Show a third dimension as a suffix in the point's name. Point names must not contain colons or brackets.
```mermaid
quadrantChart
    title Workflow priorities - Value vs Viability
    x-axis Low viability --> High viability
    y-axis Low value --> High value
    quadrant-1 Start here
    quadrant-2 Big bet
    quadrant-3 Deprioritize
    quadrant-4 Easy but small
    Pipeline review prep - vel H: [0.85, 0.85]
    Contract intake - vel M: [0.5, 0.85]
    Invoice triage - vel L: [0.15, 0.15]
```
Label axes with the direction that means "good" so the top-right is always the place to start.

## Slides and documents
One idea per diagram and few nodes (about eight at most for a slide), large labels, left-to-right where it fits a landscape slide. Slides can't render Mermaid fences; export to an image (see `formats-and-surfaces.md`). In long documents, reuse the same shapes and names in every diagram.
