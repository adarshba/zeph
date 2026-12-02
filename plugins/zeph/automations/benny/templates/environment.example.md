# Benny environment: <name>

Read by the zeph `benny` skills. Rules here override the skills. Keep this file out of any repository.

## Rules

- Alerts arrive in `#<alerts-channel>` (`<channel-id>`). Reply only in an alert's thread.
- Sign every verdict with a blank line and `<sign-off>`.
- Critical user paths: `<path>`, `<path>`. The verdict's `Users:` line reads `<label>:`.
- Off limits: `<system or tool benny must never touch>`.
- Unattended runs may post without approval: `<yes|no>`.

## Topology

| | `<cloud or region A>` | `<cloud or region B>` |
|---|---|---|
| Account / project | | |
| Hosts | | |
| Request path | `<CDN> → <load balancer> (<firewall>) → <edge proxy> → <mesh> → pods` | |
| Services | | |

## Data sources

- **`<source>`**: what it answers, the time field, the indices or streams, its quirks.

Which to try first:
- Client IP, path, user agent: `<first>`, then `<second>`.
- Counts by code, country or rule: `<source>`.

## Known patterns

- **`<pattern name>`**: the signature (who, which paths, which codes, how long) and the usual fix.

## Incident documents

Format reference: `<doc or link>`. Publish under `<space or page>`, titled `<dd-MM-yyyy> : Sev-<n> - <brief>`.
