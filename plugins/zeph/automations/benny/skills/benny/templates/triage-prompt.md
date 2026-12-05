# Triage prompt

The prompt an unattended run sends. A poll run finds the new alerts itself; an event-driven run fills one alert's coordinates from its trigger.

```text
Run the zeph benny skill unattended.

Alerts: <channel-id, thread-ts of one alert> or, for a poll, every root message in the alert channel from
~/.config/zeph/benny.md posted in the last <window> whose thread has no benny verdict and no human reply yet.

For each alert, freeze its coordinates before any work. If either is missing or the channel is not the one in
~/.config/zeph/benny.md, skip that alert without posting.
Post no progress messages. If that file's Rules allow unattended posting, end with exactly one verdict in each
alert's thread. Otherwise post nothing and leave each drafted verdict in the run log.
```
