# Triage prompt

The prompt a scheduled or event-driven run sends for each new alert. Fill the coordinates from the trigger.

```text
Run the zeph benny skill on one alert, unattended.

Alert: channel <channel-id>, thread <thread-ts>.

Freeze those coordinates before any work. If either is missing or the channel is not the one in
~/.config/zeph/benny.md, stop without posting.
Post only if that file's Rules allow unattended posting; otherwise leave the drafted verdict in the run log.
Post no progress messages. End with exactly one verdict in the alert's thread.
```
