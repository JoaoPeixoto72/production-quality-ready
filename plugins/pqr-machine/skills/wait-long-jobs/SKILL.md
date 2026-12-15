---
name: wait-long-jobs
description: "Use BEFORE starting, delegating or awaiting any job over 10 s: download, install, build, render, paid or remote generation, a subagent that runs one. Estimate once, wait once, look once. Hooks also inject the rule at every start."
allowed-tools: Read Bash
---

# wait-long-jobs

Each look at a running job re-reads the whole conversation and costs tokens; a
job that waits costs none. A loop inside one command (a script that sleeps and
checks by itself, then returns once) also costs none: what costs is every
return to the conversation. Agents that polled model downloads spent almost as
many tokens as the downloads were worth. So: measure once, wait once, look once.

## Start quiet

Start the job with its progress bars off and its output in a file
(`<cmd> > "$TMP/job.log" 2>&1`), or as a background task of the harness. The
progress never streams into the conversation.

## Small job

A package install, or a pull under about 1 GB: the first look comes at 10 s or
later, once. It is normally done. If not, treat it as large.

## Large job

1. At 10 s after the start, measure once: the bytes on disk before and after a
   10 s pause, or the percentage in the last line of the log.
   `python "<this skill folder>/scripts/eta.py" <file-or-folder> <total-bytes>`
   does the bytes version and prints one line: rate, left, ETA in seconds.
2. ETA = size left / rate. Wait for it in **one** command (a `sleep`, or the
   harness's own wait), at most about 9 min per call; chain calls for a longer
   wait without looking in between.
3. Look **once** at the end: the size, or the last line of the log. Never the
   whole log.
4. Not done: estimate again from the new rate and wait once more. The 10 s rate
   is usually a ceiling (the start is slow: 15 GB estimated at 1 h 29 min took
   9 min), so when the first ETA is over 20 min, re-measure once after 1 to 2
   min and wait on the better number.

Several jobs at once: wait once for the longest ETA.

## Remote job (CLI, API, MCP)

A job computed elsewhere (a cloud render, a paid generation, a remote build, an
MCP tool that starts work) is waited for the same way:

1. If the call blocks until the result comes back, await it with a timeout
   above its usual duration. Nothing else.
2. If it returns a job id, take the ETA from the service (an ETA or queue field,
   the model's usual time, the last run of the same job) and wait once for it.
   Then check the status once. Not done: estimate again and wait once more.
3. If the service offers a blocking wait, a `--wait` flag, a webhook or a
   notification, use it instead of status checks.
4. If status checks cannot be avoided, put them in **one** command: a script
   that checks every 15 to 60 s by itself and returns only on done, failed or a
   ceiling time, with one line of result. Never a status call per turn.

Several remote jobs at once: one script waits for all of them and returns once.

## A job that does not run

A job that waits without running (queued, locked, out of RAM, no progress in
the 10 s) is named in one line at once, with the reason, to the owner.

## In a brief to a subagent

A brief that downloads or installs names this skill (`wait-long-jobs`) and
repeats the rule: quiet start, output in a file, one measure at 10 s (or the
service's ETA for a remote job), one wait for the ETA, one look at the end; any
unavoidable status checks inside one command that returns once.

## How it comes in by itself

A skill is loaded only when the model thinks of it, and a session that
launched long renders through subagents forgot to name it in their briefs
(15-12-2026). So the plugin's `hooks/hooks.json` adds the short rule at the
start of every session (SessionStart) and of every subagent (SubagentStart);
the text is in `hooks/sessao.json` and `hooks/agente.json`, the same in both.

## Boundary

This skill times a wait. It does not choose what to download or install, and it
closes no verdict.
