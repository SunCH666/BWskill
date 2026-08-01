# Canonical content manifest schema

Save UTF-8 CSV with one row per Douyin post. Required columns appear first; optional columns may be blank.

| Column | Meaning |
|---|---|
| post_id | Stable Douyin item/video ID; never fabricate one |
| canonical_url | Canonical share or web URL |
| published_at | ISO 8601 date/time with timezone when known |
| title | Display title or first caption line |
| caption_raw | Unmodified post caption |
| content_type | video, image, live-replay, article, or unknown |
| duration_seconds | Numeric duration when known |
| hashtags | Pipe-separated normalized hashtags |
| mentions | Pipe-separated mentioned accounts |
| likes | Metric snapshot at collection time |
| comments | Metric snapshot at collection time |
| shares | Metric snapshot at collection time |
| favorites | Metric snapshot at collection time |
| collected_at | ISO 8601 collection timestamp |
| source_method | official-export, browser, local-file, or manual |
| local_media_path | Absolute or project-relative media path |
| transcript_path | Transcript Markdown path |
| status | inventoried, media-ready, transcribed, analyzed, or missing |
| notes | Gaps, uncertainty, or acquisition errors |

Do not overwrite raw caption or metric values during cleaning. Add derived columns such as `topic_primary`, `hook_type`, and `performance_percentile` only after the base inventory is stable.

