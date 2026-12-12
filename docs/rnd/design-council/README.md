# Design council

The design council sits outside gzkit, in its own repository, `tvproductions/gzkit-council`, and liaises with the owner (round 0001's decision, 2026-12-12). Its charter, rounds, decisions, rationale and the `gz-council` skill live there; gzkit's rules, hooks and ceremony do not reach it.

The council reads gzkit only through `gh`, at a named commit. gzkit's operating agent reads the council the same way, for example a round's decision:

```
gh api -H 'Accept: application/vnd.github.raw' 'repos/tvproductions/gzkit-council/contents/rounds/<NNNN-slug>/decision.md'
```

A decision enters gzkit only through its operating agent, under gzkit's rules, and the commit that carries it out cites the round. Why the council sits outside: `rationale/perch.md` in that repository.
