---
name: wait-long-jobs
description: "Time any download, model or weights pull, install, big build or render that runs over 10 s: measure the rate once, wait once for the end, look once. Also in every brief to a subagent that downloads. Not for jobs under 10 s."
allowed-tools: Read Bash
---

# wait-long-jobs

Each look at a running job re-reads the whole conversation and costs tokens; a
job that waits costs none. Agents that polled model downloads spent almost as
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

## A job that does not run

A job that waits without running (queued, locked, out of RAM, no progress in
the 10 s) is named in one line at once, with the reason, to the owner.

## In a brief to a subagent

A brief that downloads or installs names this skill (`wait-long-jobs`) and
repeats the rule: quiet start, output in a file, one measure at 10 s, one wait
for the ETA, one look at the end.

## Boundary

This skill times a wait. It does not choose what to download or install, and it
closes no verdict.
