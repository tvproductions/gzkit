# Design council

The design council sits outside gzkit, in its own repository, `tvproductions/gzkit-council`, and liaises with the owner (round 0001's decision, 2026-12-12). Its charter, rounds, decisions, rationale and the `gz-council` skill live there; gzkit's rules, hooks and ceremony do not reach it.

The council deliberates on committed gzkit work, read only through `gh` at a named commit, and it works through the owner: directives and outcomes pass between the council and gzkit only through the owner. When the owner points gzkit's operating agent at a decision, the agent reads it through `gh`, for example:

```
gh api -H 'Accept: application/vnd.github.raw' 'repos/tvproductions/gzkit-council/contents/rounds/<NNNN-slug>/decision.md'
```

A decision enters gzkit only through its operating agent, under gzkit's rules, and the commit that carries it out cites the round. Why the council sits outside: `rationale/perch.md` in that repository.
