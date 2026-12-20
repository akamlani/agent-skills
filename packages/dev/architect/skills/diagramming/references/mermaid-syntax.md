# Mermaid Syntax Cheat Sheet
Quick reference and the pitfalls that most often break rendering. Mermaid is picky: one stray character can blank the whole diagram, so check a diagram against this list before delivering it.

## Flowchart
Direction after `flowchart`: `TD`/`TB` top-down, `LR` left-right, `RL`, `BT`. Shapes: `[ ]` rectangle, `( )` rounded, `([ ])` stadium, `[( )]` database, `[[ ]]` subroutine, `{ }` decision, `(( ))` circle. Arrows: `-->` solid, `---` plain line, `-.->` dotted, `==>` thick; label with `-->|text|` or `-- text -->`.
```
flowchart TD
    id1[Rectangle] --> id2(Rounded)
    id2 --- id3([Stadium])
    id3 -.-> id4[(Database)]
    id4 ==> id5[[Subroutine]]
    id5 -->|label| id6{Decision}
    id6 -- text --> id7((Circle))
    subgraph grp[Group title]
        id8 --> id9
    end
```

## Sequence diagram
```
sequenceDiagram
    autonumber
    participant A as API
    actor U as User
    U->>A: solid arrow (request)
    A-->>U: dashed arrow (response)
    A-xU: lost message
    Note over U,A: spans both
    alt condition
        A->>U: branch one
    else other
        A->>U: branch two
    end
    opt optional step
        A->>U: sometimes
    end
    loop every minute
        A->>A: poll
    end
```

## State diagram
```
stateDiagram-v2
    [*] --> Idle
    Idle --> Running: start
    Running --> Idle: stop
    state Running {
        [*] --> Working
        Working --> Paused: pause
    }
```

## ER diagram
`ENTITY ||--o{ OTHER : label` where the symbols read as cardinality: `||` exactly one, `o|` zero or one, `}o` zero or many, `}|` one or many. Quote labels containing spaces. Attributes go in a block: `string id PK`, `string owner_id FK`.

## Class diagram
`classDiagram`, then `class Name { +method() Type }`, relationships `A <|-- B` inheritance, `A *-- B` composition, `A o-- B` aggregation, `A --> B` association, `A <|.. B` realization.

## Other diagram types (one-line syntax; examples in `diagram-types.md`)
- **quadrantChart:** `title`, `x-axis Left --> Right`, `y-axis Bottom --> Top`, `quadrant-1..4` (1 is top right, counterclockwise), points as `Name: [x, y]` with both values 0 to 1. Keep point names free of colons and brackets.
- **gantt:** `title`, `dateFormat YYYY-MM-DD`, `section Name`, tasks as `Name :status, id, start, duration` where status is optional (`done`, `active`, `crit`, `milestone`) and start may be `after <id>`. Keep colons out of task names; dates must match `dateFormat`.
- **timeline:** `title`, optional `section Name`, then `Period : Event : Event`. Separate events with colons, not commas.
- **mindmap:** one root, hierarchy by indentation; shapes like `[text]`, `(text)`, `((text))`.
- **journey:** `title`, `section Name`, tasks as `Name: score: Actor, Actor` with score 1 to 5.
- **gitGraph:** `commit id: "x"`, `branch name`, `checkout name`, `merge name tag: "v1"`; quote branch names that look like keywords.
- **Front-matter title:** a leading `---\ntitle: "Text"\n---` block adds a title on current renderers (documented for flowcharts; support varies by diagram type and viewer, so fall back to a caption line above the block if it doesn't show). It must be the first thing in the block.

## Pitfalls that break rendering
- **Reserved words as node IDs.** Never use `graph`, `end`, `subgraph`, `class`, `click`, `style`, or `linkStyle` as an ID, even when it matches a real file or module name (a `graph.py` module, say). Pick a distinct ID such as `graphmod` and keep the real name in the label. A lowercase `end` in a label also ends a block early; use `End` or quote it: `A["end"]`. These are a common source of silent parse failures.
- **Special characters in labels** — parentheses, brackets, braces, quotes, `#`, `;` — confuse the parser. Wrap the label in double quotes: `A["Charge (retry)"]`. In sequence messages, avoid `;` and `#`.
- **IDs are not labels.** Give each node a short unique ID (letters, digits, underscore; no spaces) and put the display text in the brackets. Reusing an ID merges two nodes silently.
- **A node ID starting with `o` or `x` right after an arrow** (`A---oB`) is read as an arrowhead; add a space or use a different ID.
- **Line breaks** in labels: use `<br/>`, not a literal newline.
- **Subgraphs:** the `direction` inside a subgraph is ignored once any node in it links to something outside. Give each subgraph a unique ID; close it with `end`.
- **Too many nodes** render as an unreadable sprawl. Split by area before it gets there.
- **Comments** start with `%%` on their own line.
- **Custom colors** (`style`, `classDef`) rarely survive dark mode or print; prefer shape and grouping to convey meaning.
- **Indentation** is free, but keep one statement per line.

## Rendering and validating
- GitHub, GitLab, and many markdown viewers render fenced `mermaid` blocks natively; some editors need a Mermaid plugin.
- A local check, when the CLI is installed: `mmdc -i diagram.mmd -o diagram.svg` (from `@mermaid-js/mermaid-cli`). It fails loudly on syntax errors. Don't install it just to validate; if it isn't available, review against this sheet and say the diagram wasn't rendered.
- The [Mermaid live editor](https://mermaid.live) is a quick manual check for the user.
