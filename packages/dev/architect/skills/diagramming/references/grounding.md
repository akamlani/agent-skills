# Grounding and Labeling
A diagram carries an implied claim: "this is how it is." These rules keep that claim honest. They apply to every diagram, and matter most when the diagram summarizes code, documents, or several sources.

## Ground every element
- Every box, arrow, and step must trace to something you read: code, config, a document, a source. Never invent components, edges, or steps to make the picture look complete.
- When the evidence has a gap, leave the gap visible (a dashed arrow or a "?" node with a note) or leave it out and say so in the caption. Don't fill it with a guess.
- Build the diagram only from what the surrounding prose has already established. If the diagram introduces something the text never mentions, either add it to the text or take it out of the diagram.

## Say what kind of diagram it is
Label the status in a caption or title line so nobody mistakes one for another:
- **As-is** — observed in the code or documents.
- **To-be** — a proposed design, not yet built.
- **Hypothetical composite** — a combination of mechanisms drawn from several sources that no single source actually implements.

## Show provenance when sources differ
When a diagram combines multiple sources, cite the source in the node label so it stays as traceable as the prose, for example `Validation (sqlglot)<br/>source 4`.

## Alternatives are a decision, not a parallel path
Two different answers to the same need (hosted tracing vs. self-hosted logging, eager vs. on-demand loading) belong in one decision node offering both. Drawing both as running at once describes a system nobody would build. Mechanisms that check *different* things at different points (a check before generation, another before execution) can coexist in one flow. Combine only what is genuinely compatible.

```mermaid
---
title: "Hypothetical unified pipeline - composite of sources, not any one implementation"
---
flowchart LR
    gen[Generate SQL<br/>sources 1, 3] --> val[Validate<br/>source 4]
    val --> choice{Execution<br/>store?}
    choice -->|hosted| hosted[Hosted tracing<br/>source 2]
    choice -->|self-hosted| selfh[Self-hosted logs<br/>source 5]
```
If a viewer ignores the front-matter title, put the same text as a caption on the line above the diagram.

## Skip it when the subject doesn't support one
If the material isn't shaped like what the diagram type needs (unrelated static facts have no pipeline; a flat list has no hierarchy), say that plainly and skip the diagram rather than forcing one.

## Keep scope tight and avoid repeats
- One concern per diagram: don't mix architecture, data flow, and directory structure in one picture.
- Collapse deep or repetitive substructure (a folder of 40 similar files) into one labeled node.
- If a diagram already drawn elsewhere in the document shows the thing well, point to it instead of drawing it again.
