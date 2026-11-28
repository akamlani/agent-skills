# Record schema

Fields for one catalog record. Read at SKILL.md step 4. The same records feed the Markdown tables, `catalog.csv`, and `catalog.json`.

| Field (JSON key) | Required | Values / format | Notes |
|---|---|---|---|
| `source_name` | yes | text | As shown on the source's own page |
| `author_org` | yes | text | Owner, maintainer, or company |
| `source_url` | yes | URL | Canonical page that was opened |
| `category` | yes | `Data`, `AI/ML`, `Product Management`, `Incubation-Innovation` | Exactly one |
| `tags` | yes | list of lowercase kebab-case words | Subtopics, e.g. `evals`, `simulation` |
| `type` | yes | `open-source`, `enterprise`, `hybrid` | Hybrid = open core or open client with paid service |
| `platform` | yes | `github`, `huggingface`, `vendor`, `other` | Where the source lives |
| `description` | yes | 1-2 sentences | Based on the page, not memory |
| `notes` | yes | text, may be `none` | Caveats, gated details, related entries |
| `license` | no | SPDX id or `unknown` | |
| `activity` | no | text with `as of YYYY-MM-DD` | Last update, stars, downloads |
| `pricing` | no | text | Enterprise or hybrid: public tiers, or `contact sales` |
| `relevance` | no | `High`, `Medium`, `Low` | Inferred; to the stated topic |
| `use_case` | no | text | Inferred; how it could be used |
| `retrieved_on` | yes | `YYYY-MM-DD` | Date the page was opened |

## Rules
- Missing facts are the string `unknown`, never blank or guessed.
- Take every field from the opened page, not a search summary; if the page is a package index, also open the repo.
- JSON stores `tags` as an array; CSV joins them with `;`.
- CSV header row uses the JSON keys in the table order above; quote fields containing commas.
- Inferred fields (`relevance`, `use_case`) are labelled `inferred` in the Markdown views.
