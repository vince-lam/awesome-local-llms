# Daily repository stats

The workflow runs once daily. Prepare pins the tracked list and UTC snapshot date. Four collection jobs fetch 25 repositories per GraphQL query, with at most two jobs running concurrently using the shared GitHub token. Each shard checkpoints successful requests. Failed batches split once, and five consecutive incomplete batches, a rate-limit response, or the 90-minute collection budget ends the pass.

## Recovery and publishing

- Use **Re-run failed jobs** to resume failed collection jobs within the same run. They restore the most recent checkpoint and only request unresolved records. Artifacts are kept for seven days. A hard cancellation can interrupt artifact upload, in which case the most recent uploaded checkpoint is the recovery point.
- Publish requires a matching checkpoint from every shard, at least 98% checked in each, and core metrics for at least 99% of the tracked repositories after excluding explicit GitHub repository-level NOT_FOUND responses. Unresolved requests stay in the denominator. Publication stops if more than 10% of the tracked list is reported unavailable. Repositories confirmed missing or unresolved retain their prior snapshot. If only publish fails its aggregate coverage check, **Re-run all jobs** to resume unresolved collection across shards.
- A manual run with `publish_run_id` can publish the saved shards from a completed main-branch run of this workflow. The same coverage and pinned-date checks apply. This skips collection and is useful when publish failed independently of collection.
- The publish job reconciles GitHub-confirmed renames, writes snapshots for the pinned date, verifies the expected rows exist, and commits the latest stats summary and freshness timestamp together. A rerun can safely repeat snapshot upserts. Runs cannot publish over a newer snapshot date. Repo detail queries that read snapshots directly can see writes before summary publication.
- The website cache is refreshed after publication. The same run updates the README on Monday and on manual dispatch. The old extra Monday scrape is removed.

## Contributor counts and owner locations

A separate job runs after core publication. It attempts up to one seventh of tracked repositories per UTC date, oldest attempts first, with a 30-minute budget. It stops if GitHub throttles the requests. Transient failures keep the last successful count. Early termination can make the rotation take longer than seven days. Successful counts appear in the next core snapshot. Existing counts seed the transition from saved snapshots.

The new contributor table is created automatically on first use. It is independent of historic snapshot storage. Owner location lookups run after contributor collection with a separate short budget, and transient failures remain eligible for retry.

## First hosted run

Check shard coverage, total elapsed and job minutes, the `Published` and `Website cache invalidated` log lines, and the timestamp on the live website. Compare contributor lookup volume and report any remaining slow batches before changing the shard limits.
