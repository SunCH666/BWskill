---
name: bwskill
description: Collect, inventory, transcribe, structure, cluster, and distill Douyin content, and apply BW's personal knowledge system to content strategy, topic selection, scripts, account diagnosis, conversion design, SOPs, courses, and reusable products. Use when the user wants to archive or analyze a Douyin account, build a searchable content library, distill a personal knowledge base, create content in BW's methodology and voice, diagnose a real-estate creator account, or turn past content into reusable intellectual property.
---

# Douyin Content Distiller

Build an auditable corpus before drawing conclusions. Preserve source links and raw text so every distilled claim can be traced back to a post.

## Workflow

1. Define scope: account URL or handle, target date range, inclusion of private/draft/deleted content, and desired deliverables. Default to all publicly accessible posts and all supplied local files.
2. Inventory local files first. Detect videos, audio, subtitle files, spreadsheets, JSON exports, screenshots, and existing copy.
3. Acquire account metadata through an official export when available. Otherwise use the configured browser skill with the user's authenticated session. Never request passwords, inspect cookies, bypass access controls, or evade anti-bot measures. Pause for login or verification when required.
4. Create `output/content_manifest.csv` using [references/schema.md](references/schema.md). Keep one row per post and never discard raw values.
5. Download or reference media only with the user's authorization. Preserve original filenames and record acquisition status.
6. Extract captions and on-screen text. Transcribe speech when subtitles are absent. Keep raw transcript separately from cleaned transcript.
7. Normalize records with `scripts/normalize_manifest.py`. Deduplicate by post ID first, canonical URL second, and content fingerprint last.
8. Analyze only after coverage is measured. Report expected posts, captured posts, transcribed posts, missing posts, and duplicates.
9. Produce the deliverables in the output contract below. Cite post IDs or URLs for non-obvious findings.

## Output contract

Create these files under the active project:

- `output/content_manifest.csv`: canonical post inventory.
- `output/transcripts/<post_id>.md`: metadata, raw transcript, cleaned transcript, and OCR text.
- `output/content_library.md`: chronological and thematic index.
- `output/distillation.md`: recurring themes, core claims, mental models, signature language, contradictions, evolution over time, and strongest evidence.
- `output/performance_patterns.md`: hooks, formats, lengths, calls to action, topics, and performance patterns; distinguish correlation from inference.
- `output/reuse_backlog.csv`: reusable ideas with source IDs, target format, angle, and priority.
- `output/coverage_report.md`: collection method, counts, gaps, failures, and confidence.

## Distillation rules

- Separate the creator's explicit claims from the analyst's inference.
- Consolidate repetitions without erasing meaningful changes over time.
- Rank ideas by frequency, distinctiveness, evidence, and audience response.
- Mark uncertain transcription or OCR instead of silently guessing.
- Do not call the archive complete unless coverage is verified.
- Treat engagement metrics as snapshots tied to collection time.
- Preserve Chinese wording for signature phrases; add concise normalized labels for retrieval.

## Apply BW's personal knowledge system

When the request is to generate, rewrite, diagnose, score, plan, or productize content using BW's methodology, read [references/personal-knowledge-system.md](references/personal-knowledge-system.md) before responding.

Apply these defaults:

1. Distinguish content for real-estate practitioners from content for home buyers or sellers.
2. Identify the audience and decision stage before choosing a topic.
3. Score the topic on audience specificity, decision stage, real cost, cognitive gap, evidence, and conversion path.
4. Use one audience, one problem, one angle, and one solution per content unit.
5. Require real evidence and never fabricate cases, metrics, platform rules, or transaction results.
6. Predict which customer type the content will attract.
7. Connect the content to a specific next step and four-layer measurement plan.
8. Preserve BW's direct, mechanism-first voice without using humiliation as a substitute for expertise.

## Resources

- Read [references/schema.md](references/schema.md) before creating or updating the manifest.
- Run `scripts/normalize_manifest.py <input.csv> <output.csv>` after each acquisition batch.
- Use `assets/reuse_backlog_template.csv` as the header template for repurposing ideas.
