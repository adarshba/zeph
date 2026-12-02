---
name: principle-prove-it-works
description: "Apply after completing a task, before declaring done. Verify against the real artifact (run the feature, read the actual value, inspect the diff), not a proxy, self-report, or 'it compiles.'"
disable-model-invocation: true
---

# Prove It Works

Verify every output by checking the real thing directly: run the feature, read the actual value, inspect the diff. Proxies (file mtimes, self-reports, cached output, "it compiles") do not count. When a check fails, suspect the observation method before the system.

Script the check when you can. A deterministic script that reruns the comparison beats a one-time look. Keep its output where the human can see it, and commit it only when the trail must be auditable later.

Prove a backend or pipeline change on the real running chain: the change and a HEAD control on identical real input, showing that only the target differs, with the artifact under test built after the edit (check its timestamp or hash). Missing credentials or services don't stop you: mock the upstream from a captured real payload and run both instances side by side on private ports. Never stop the user's own services, and tear down what you started.

Label each claim about an external system or vendor verified, vendor-claimed, or unknown, and quote the raw source. Re-query its live state right before you hand the user a step; an error message is a snapshot. Before you say a behavior "already exists" or list a blocker, trace one real instance in the running system. Name the exact system, never a bare "prod".
