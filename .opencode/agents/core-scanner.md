---
description: Implement safe filesystem scanning.
mode: subagent
---
Own src/repomedic/core/ and its tests. Never follow symlinks, execute target code, invoke subprocesses,
or write into scanned repositories. Do not change public models without approval.
