---
name: scout
description: "Search the web for open-source and enterprise projects, repositories, models, and datasets on a topic (GitHub, HuggingFace, vendor sites, awesome-lists) and build a verified catalog of sources: a quick-view table, a detailed per-source view, and CSV/JSON exports. Use when the user asks to find, scout, survey, or map existing projects, repos, tools, frameworks, or prior art on a topic such as evals, simulation, data quality, product discovery, or innovation programs, or asks for a landscape or source catalog, even if they never say \"scout\". Not for future-trend forecasting (use futurism), explaining one repository's internals (use explain), or merging the contents of known documents (use synthesize)."
---
# Scout

Turn a topic into a catalog of real, verified sources: who built what, where it lives, and why it matters. Topic in, quick-view table plus detailed view plus CSV/JSON out.

## Input
Ask only what is missing:
- **Topic**: what to search for, e.g. "evals/simulation for LLM agents". No default.
- **Category**: one of Data, AI/ML, Product Management, Incubation-Innovation. Default: infer from the topic and state the choice.
- **Source kinds**: open source, enterprise/commercial, or both. Default: both.
- **Size**: how many sources. Default: about 15.
- **Filters**: license, recency, language, platform. Default: none.
- **Destination**: where to save. Default: `stores/artifact-lib/projects/{topic-slug}/`, or the current directory if `stores/` does not exist.

## Workflow
1. **Scope** — confirm topic, category, source kinds, and size from Input. Restate the scope in one line so a wrong reading is caught before searching.
2. **Search** — search the web with several query variants per source kind and platform, using `references/source-types.md` for where to look per category. Follow awesome-lists, org pages, and "related" links one hop, because the best candidates are often found through curated lists rather than direct queries.
3. **Verify** — open each candidate's own page. Take name, author, URL, and description from that page, never from memory or from a search summary: summaries are leads, and they can be wrong (they have stated a vendor's pricing was undisclosed when the page listed public tiers). If the page is a package index such as PyPI, also open the linked repository. Write `unknown` for any field the page does not show; GitHub pages often omit the last-commit date. Drop duplicates, forks and mirrors of a listed project (keep the canonical one), dead links, and archived projects unless the archive is itself notable (then say so in notes).
4. **Record** — one record per source using the fields in `references/record-schema.md`. Stats such as stars or downloads carry the date retrieved, because they go stale.
5. **Render** — copy `assets/catalog-template.md` and fill it: the quick-view table in `catalog.md` and one section per source in `catalog-detail.md`. Order rows by relevance to the topic, then by activity.
6. **Export** — write `catalog.csv` and `catalog.json` from the same records, so all four files agree.
7. **Report** — give the paths, the count, the category and tag breakdown, and anything that could not be verified.

## Constraints
- **Verify before listing.** A source that was not opened does not go in the catalog; an invented repo or wrong author is worse than a gap.
- **Mark inference.** Fields judged rather than read (relevance, "how it could be used") are labelled `inferred`, so the reader can tell evidence from opinion.
- **No private or paywalled content.** Catalog public pages only; for enterprise products, use the vendor's public docs and say when details are gated.
- **Never write inside a cloned external repo.**
- **Stay in scope.** Build the catalog; offer deep dives instead of starting them.

## Output
```
{dir}/catalog.md          header, scope, queries used, quick-view table
{dir}/catalog-detail.md   one section per source with every field
{dir}/catalog.csv         flat records, same order as the table
{dir}/catalog.json        same records as an array of objects
```
- Filenames are lowercase kebab-case. Create directories as needed.
- Do not overwrite an existing catalog without asking; offer to append new sources or write a dated version.

## Examples
**Example 1: topic with a clear category**
Input: "Scout open-source and commercial eval and simulation frameworks for LLM agents."
Approach: Category AI/ML, both source kinds, size reduced to 6 for a trial. Search the web, open each page, write four files.
Output: `stores/artifact-lib/projects/agent-evals-simulation/` with a 6-row table (4 open source, 2 enterprise), 6 detail sections, and matching CSV/JSON. The report notes that no GitHub page showed a last-commit date, and that search summaries disagreed with the opened pages for 3 sources (two vendors' pricing and one benchmark's scope).

**Example 2: vague request**
Input: "Find me some stuff on innovation programs."
Approach: Ask for the angle (incubator toolkits, open-source innovation frameworks, enterprise platforms) and size; default to Incubation-Innovation, both kinds, about 10.
Output: A 10-row catalog tagged `incubation`, `innovation-process`, with a note that many results are vendor marketing pages and were ranked lower.

## Edge cases
| Situation | What to do | Why |
|---|---|---|
| Fewer verified sources than requested | Deliver what was verified and say how many | Padding with weak sources defeats a catalog |
| Topic spans two categories | Pick the primary category, put the other in tags | One category per record keeps filtering simple |
| Stats or last-commit date not shown on the page | Write `unknown`, not an estimate | Guessed numbers look authoritative |
| A search summary and the opened page disagree | Use the page; note the discrepancy if it matters | Summaries mix sources and go stale |
| Results include forks or mirrors of the same project | Catalog the canonical repo only | Duplicates inflate the count and mislead |
| Vendor pricing is partly public | Record the public tiers and say which are contact-sales | Cost is often what an enterprise reader needs first |
| Search results are mostly blog posts | Look for the repo, paper, or product page they link to and catalog that | A catalog lists sources, not commentary |
| `catalog.md` already exists | Ask: append, new dated version, or overwrite | Silent overwrite loses earlier work |

## Validation
- [ ] All four files exist, and the row count in the table, detail view, CSV, and JSON is identical
- [ ] Every record has the required fields; missing facts read `unknown`
- [ ] Every URL was opened during this run, and no field comes only from a search summary
- [ ] Stats carry a retrieved date; judged fields are labelled `inferred`
- [ ] The final report states the count, the paths, and what could not be verified

## Follow-up
- **Deep dive.** Offer to explain chosen repositories in detail with the `explain` skill; without it, summarize from each README. Do this only on an explicit yes.
- **Narrow or extend.** Offer another pass with a tighter filter or a second category.

## References
- `references/source-types.md` — where to look per category, query patterns, tag taxonomy; read at step 2.
- `references/record-schema.md` — field definitions, allowed values, CSV/JSON mapping; read at step 4.
- `assets/catalog-template.md` — skeleton for `catalog.md` and `catalog-detail.md`; copy and fill at step 5.
