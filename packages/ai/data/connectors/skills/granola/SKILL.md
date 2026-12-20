---
name: granola
description: "Export Granola meeting transcripts (or AI summaries and notes when transcripts aren't available on the user's plan) for a date range to local markdown files, organized by date and title, with an index. Make sure to use this skill whenever the user wants to export, download, save, back up, or archive their Granola meetings, notes, or transcripts, even if they don't say 'Granola' explicitly. Triggers on phrases like 'Granola transcripts', 'meeting transcripts to files', 'export my meetings', 'save transcripts locally', 'back up last week's meetings', or 'dump my meeting notes to markdown'. Not for answering questions about meeting content (use the Granola query tools directly) or for calendar scheduling."
---
# Granola Export
Save Granola meetings for a date range to the local filesystem as one markdown file per meeting, grouped into date folders, plus an `index.md`.

The Granola connector exposes `list_meetings`, `get_meetings`, `get_meeting_transcript`, and `list_meeting_folders`. Tool names carry a connector prefix that varies by setup, so match on the bare names.

## Workflow
1. **Scope** the date range and whose meetings
2. **Choose the destination**
3. **List, probe, and get approval**
4. **Fetch and write files**
5. **Report**

### 1. Scope
Ask for a date range if the user didn't give one — guessing would export the wrong set.
- `this week`, `last week`, `last 30 days` map to `list_meetings`' `time_range` (`this_week`, `last_week`, `last_30_days`). A custom range uses `time_range: custom` with inclusive ISO `custom_start` / `custom_end`.
- "Everything" isn't supported (no bulk export). Say so and offer the widest range that is, or month-by-month chunks.
- Free Granola plans only expose the last 30 days. If the range reaches further back, relay the upgrade notice rather than quietly reporting a short list.
- Default to the user's own meetings (set both `involvement` conditions to true), because a personal export that silently pulls in Team Space meetings is a surprise. State this assumption in step 3 and widen it if asked. If the user names a folder or project, find its ID with `list_meeting_folders` and pass `folder_id`.

### 2. Destination
Ask for a destination root, or default to `stores/artifact-lib/granola/`. Create directories as needed.

```
{destination}/
├── index.md
└── {YYYY-MM-DD}/
    └── {YYYY-MM-DD}-{title-slug}.md
```

Use each meeting's local date. Build slugs as lowercase kebab-case: drop `/`, `\`, and other unsafe characters, cap at ~80 characters, and use `untitled` for empty titles. If two files on one day collide, append the first 8 characters of the meeting ID.

### 3. List, probe, and get approval
Call `list_meetings`. Then fetch the transcript for the first meeting only, to learn whether `get_meeting_transcript` works on this plan — better to know now than halfway through an export the user approved as "transcripts".

Show a table before downloading anything:

| Date | Title | Meeting ID |
|---|---|---|

Under it, state: total count, earliest → latest date, the scope assumption (own meetings vs. all), and whether you'll write **full transcripts** or **summaries only**. Over ~50 meetings, offer to split by week or month, since each transcript passes through your context. Wait for the user to approve or narrow. Zero matches: say so and offer another range.

### 4. Fetch and write files
Work one meeting at a time: fetch, write the file, move on. Get dates, participants, notes, and AI summaries from `get_meetings` (up to 10 IDs per call); get the text from `get_meeting_transcript` (one ID per call; returns `id`, `title`, `transcript`).

Transcripts can exceed 300K characters. Write each to its file immediately and don't repeat its text in the conversation — the user can't usefully read it there, and it would crowd out the context you need for the rest of the batch.

Skip files that already exist and count them as skipped, so a re-run is safe and never overwrites earlier work.

```markdown
---
title: "{title}"
date: {YYYY-MM-DD}
meeting_id: {id}
participants: [{names}]
source: transcript   # or: summary
---

# {title}

{transcript text}
```

**Fallback.** If a transcript can't be fetched (per-meeting error, or the tool is unavailable), write the AI summary and private notes from `get_meetings` instead, set `source: summary`, and open the body with `> Summary only — not a verbatim transcript.` followed by `## Summary` and `## Notes` sections. The `source` field is what lets the user tell a verbatim record from a summary months later. If the step 3 probe already showed the tool is unavailable, use summaries for the whole batch without retrying.

**Failures.** One bad meeting must not sink the batch. If neither transcript nor summary can be retrieved, note the title and continue. Keep a tally of full transcripts, summary fallbacks, skipped, and failed.

Finish by writing `{destination}/index.md`: a table of date, title, source, and relative link for every file in the export folder (including earlier runs), so the backup is browsable and greppable.

### 5. Report
End with a plain-language summary in the conversation, in exactly this format:

```
✅ Downloaded {N} meetings to {destination}/
   • {X} full transcripts  •  {Y} summary fallbacks  •  {Z} failed

📁 [Open folder](computer://{destination}/)
📅 {earliest date} → {latest date}
```

`N` is files created this run (X + Y). Below the block, add a line for any files skipped as already exported, and list the titles of failed meetings so the user knows what's missing. If the environment doesn't support `computer://` links, give the absolute folder path instead.
