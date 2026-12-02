# zeph

## Done
- [x] Import the upstream plugin (0.15.50, plus the `automations/benny` pack) into `plugins/zeph`
- [x] Rename to zeph: `/zeph:pilot`, `/zeph:help`, `zeph:pilot-agent`, `setup-zeph`, `zeph-models`
- [x] Validate marketplace and plugin; 345 local links resolve; bundled tests match upstream

## Next: harness-neutral wording
56 files and 206 mentions name Cursor. Skills should speak in neutral terms, with one mapping file per harness.

- [ ] Pick the neutral vocabulary: "spawn a subagent" (`Task`), "ask a multiple-choice question" (`AskQuestion`),
      "the general-purpose agent" (`generalPurpose`), "the models rule" (`~/.cursor/rules/zeph-models.mdc`)
- [ ] Turn `docs/harness/claude-code.md` into a neutral → harness map; add `cursor.md` if Cursor stays supported
- [ ] Rewrite the 22 skill preambles to "read `docs/harness/<your harness>.md`"
- [ ] Decide on Cursor-only parts: Bugbot (21 mentions), Custom Mode, cloud agents, `automations/benny`
- [ ] `agents/pilot-agent.md` searches `~/.cursor/plugins/` for `skills/pilot/SKILL.md` and takes the highest version;
      make it harness-neutral and pin it to the zeph copy
- [ ] `agents/pilot-agent.md` `model:` holds a Cursor slug (`claude-opus-5-5-xhigh-fast`)

## Later: personalise
- [ ] Merge `~/.claude` rules, skills and hooks in; drop what overlaps
