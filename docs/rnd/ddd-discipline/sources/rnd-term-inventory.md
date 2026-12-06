# Term decisions held in R&D records — inventory, 2026-12-06

**Counts.**
- **Records existing:** 137 tracked text files. These are the 14 run records `docs/rnd/*.md` (excluding `docs/rnd/ddd-discipline.md`, the new run, which is untracked) and 123 files under `docs/rnd/*/` (views, advice files and source extracts). There are also 24 gitignored local binaries, operator-placed source PDFs/xlsx/accdb/zip whose verbatim extracts are committed (`contractor-kit/sources/.gitignore`, `repair-work-organization/sources/.gitignore`).
- **Read in full:** 137 of 137 text files. The 24 binaries were not read; their committed extracts were.
- **Term entries found:** 250, numbered T1–T250 below. That figure counts borderline entries, each flagged. It excludes source-file annotations and usages, which are listed separately.

**How this was read (provenance).** Thirteen parallel subagent tracks each read an assigned set of files in full with the Read tool, line 1 to end, and reported entries with line numbers. Together the tracks covered 136 files. The compiler read the 137th (`renewing-vows/sources/eu-easa-amp-compliance-checklist.md`, which no track was assigned) and found no term decision in it. The compiler re-checked 36 cited lines against the files (`sed -n`), and all 36 matched. The checked lines were `repair-work-organization.md:128,187,259,465`, `contractor-kit.md:306,1052,1485,2983,3053,3207`, `vocabulary-matrix.md:55`, `inspection-method.md:225,275,280`, `conceptual-model.md:681`, `design-amendment.md:530`, `ghi-batch-closure.md:304`, `check-outcome-reporting.md:204`, `hexagonal-specification.md:638,683,2141`, `renewing-vows.md:1868,1980,2095,2241,2295,2376,2419,3102,3450,4433`, and `doctrine-merge.md:72,141,142,364,467`. Every other line number and quote is as the reading track reported it and has **not** been independently re-checked. Treat those as reported, not verified.

**Conventions.**
- Paths are relative to `docs/rnd/`.
- "op:" gives the operator's words as the record quotes them.
- Dates marked "inf." are inferred from the record's opening line or nearby dated headings, not stated in the entry.
- `[#1421]` marks a term GHI #1421 names.
- `(borderline)` marks an entry that names a schema or identifier, defines a status, or rules a model rather than a word.
- Quotes are verbatim, with `[...]` marking elisions.

---

## 1. Term entries, by record

### big-picture-skill.md (2026-09-19)
- **T1** `:75-88`, `## decision · retain reports and preserve the interpretive purpose`. Defines **rotation**: "Retain every published report. Rotation manages the current report and historical access, not deletion after a count or age threshold." op: "[...] Yes, retain the reports." Dated 2026-09-19. (borderline: the agent's definition, written from the operator's "retain")
- **T2** `:102-110`, `## decision · save and log when presented; research instruction quality`. Defines **publication**: "Publication records the assessment received; it does not imply operator endorsement of its conclusions." op: "[...] Yes, "save and log when presented."" Dated 2026-09-19. (borderline)
- **T3** `:165-177`, `## decision · operator funds delivery`. Adopts the skill name **`gz-big-picture`**. op: "Approve the R&D outcome. Write and deliver `gz-big-picture` [...]". Dated 2026-09-19. (borderline: a skill name)

### ghi-landscape-reorganization.md (opened 2026-09-20)
- **T4** `:148-162`, `## decision · the residue is defined by what an issue needs in order to end`. Defines **residue**: "none of them can be ended by writing code". No operator words quoted. (borderline: an agent finding accepted at sign-off) The family names F1–F12 (`:197-225`) are "a *reading*, not a measurement" (`:206`) and are not ruled.

### design-amendment.md (opened 2026-09-27)
- **T5** `:396-406`, `## decision · Q7 — the noun is "amendment"`.
  - Adopts **amendment**.
  - Rejects *revision*, *engineering change notice*, *erratum*, *correction*, *patch* and *supersession* (as the name of the act).
  - Ruling: "*engineering change notice* sits too close to *work order*, which canon reserves for a GHI; *erratum* and *correction* imply the original was wrong (#611's premise); *patch* collides with patch release; *supersession* names the effect on the old REQ, not the act. Operator, verbatim: *"A, amendment"*."
  - Dated 2026-09-27 (inf.).
- **T6** `:511-531` (and row 4(c), `:691`), `## decision · Q8 — DDD's language arm gets its own R&D run; "amendment" waits for its home`.
  - Holds *amendment* in this record. Rejects "(B) settle the home inside this run; (C) put the term into PRD § 2.1 now".
  - Ruling: "The "amendment" term lands in the glossary once that run names the glossary's home."
  - op: "okay, I was wrong, he keeps CONTEXT.md - I hope that is a canonical way to refer to a DDD glossary/DSL. We need option A to make up for this lapse."
  - Dated 2026-09-27 (inf.).
- **T7** `:427-436`, `## source · gzkit already has a glossary, in the PRD`. Quotes the 2026-09-17 ruling from `.gzkit/handoffs/rulings.jsonl:893` (not read):
  - Quoted ruling: "`GLOSSARY.md` at repo root, following MPAS's CONTEXT.md in function; the name differs because `gz context <ADR-ID>` already holds the word (verbatim: "yes ==> GLOSSARY.md at repo root")."
  - So *CONTEXT.md* was rejected as the file name on 2026-09-17.
  - The record continues: "The premise was false: PRD § 2.1 existed. [...] Canon now declares two glossary homes, and neither has a validator."
- **T8** `:172-175`, `:227-238`, `## decision · Q3 — full Gate 5 attestation; a mini pipeline exists`. Chooses **attestation** over *acknowledgement* for an amendment's Gate 5: "Settled: attestation, not acknowledgement; [...]". op: "A, full attestation, retiring attested canon needs attestation. [...]". (borderline)
- **T9** `:541-562`, `## decision · Q9 — amendment and REQ identifiers`. Adopts `AMD-0.0.32-01`, `REQ-0.0.32-A01-01` and `TASK-0.0.32-A01-01-01`; forms A′ and B were not taken. op: "Yes, the amend is BEST as the last suffix - almost no matter what. So, yes to "A"". (borderline: identifiers)
- **T10** `:375-380`, `## decision · the tooling and the aircraft are two separate things`. Distinguishes **tooling** ("the five shipped surfaces, the harness skill copies, the generated hooks") from the adopter's **records** ("the ledger and what accrues beside it"). op: "I think we have a match." (borderline)

### ghi-batch-closure.md (opened 2026-09-27)
- **T11** `:304-317`, `## decision · this run's terms are held until the DDD run names the glossary's home`. The record's explicit term-holding entry:
  - "**readiness** — whether an open GHI can be ended by an agent now: R1 ready, R2 ruling, R3 sequence, R4 design. _Avoid_: *route* (which `ghi-triage` already uses for authority)."
  - "**landing queue** — the R1 issues, in the order the single writer lands them. _Avoid_: *batch* (implies batch-closing, which `ghi-close` forbids)."
  - "**ruling docket** — the R2 issues, each with the decision it needs, its options and a recommended answer, for the operator to rule on in one sitting. _Avoid_: *backlog*, *punch list*." `[#1421: punch list]`
  - No operator words ratify the three terms. Their concepts come from operator-ruled Q1 and Q2, and the run was signed off "Fund, go on rows 2 and 4" (`:387`). Dated 2026-09-27 (inf.). UNCERTAIN whether these count as operator-ruled.
- **T12** `:335-343`, `## decision · Q5 — readiness is one structural enum; the docket's prose is asked live`. Makes `readiness` the structural enum. op: "Enum in input; rulings asked live (Recommended)". Dated 2026-09-27.
- **T13** `:244-250`, `## decision · Q1 — the batch capability targets both populations from one fan-out`. Names **landing queue** and **ruling docket**. op: "Both, one fan-out (Recommended)". (borderline: the names are the agent's text)
- **T14** `:256-265`, `## decision · Q2 — the capability lives in ghi-triage, not a new ghi-batch skill`. `ghi-batch` is not taken: "the answer to the challenge's *"should that become a ghi-batch skill?"* is **no**." op: "Extend ghi-triage (Recommended)". (borderline)
- **T15** `:33-35`, `## source · ghi-triage's mechanical route cannot answer the measurement question`. "That is **authority**, not **readiness**." (borderline: an agent distinction)
- **T16** `ghi-batch-closure/sources/rubric.md:10-15`. Defines `R1-ready`, `R2-ruling`, `R3-sequence` and `R4-design`. (borderline: agent-authored fan-out instructions)

### four-records.md (opened 2026-10-30; decisions inferred 2026-10-30 unless stated)
- **T17** `:68-79`, `## source · on the candidate shapes offered so far`. Keeps **feature/value bundle** "for now". Rejects Gherkin (which "stays BDD validation") and SAFe Feature/Epic: "SAFe-style Feature/Epic is judged to carry agile's baggage." op: "[...] I do think agile's feature/epic is useful but plays too heavily into agile's "baggage" as well. feature/value bundle, for now, is our best stand in [...]". Dated 2026-10-30.
- **T18** `:83-98`, `## source · the four records, locked, and their mapping to the ADR/OBPI system`. Quotes the contract's Rulings of 2026-10-30. Gives the stand-ins **catalog item**, **feature/value bundle**, **work package** ("the OBPI's essence carried forward") and **release package**. Also: "Left open for R&D: the names".
- **T19** `:191-198`, `## decision · the bill-of-materials shape does not fit; turn to first principles`. Rejects *model bill* and *configuration bill*: "No literature shape is adopted." op: "not really, what is our first principles list?"
- **T20** `:200-212`, `## decision · the four named`. Records **REQ catalog**, **feature pack**, **work pack** and **release pack**: "A work pack is the OBPI, and it matches TASKs to REQs." The candidates theme, pitch, kit and Minimum Marketable Feature were not taken. Corrected by T27. op: "REQ catalog with fdau familiy.cap.? structure, feature pack, work pack, release pack - work packs ARE OBPIs and match TASKs to REQs".
- **T21** `:214-222`, `## decision · the catalog's third level is the outcome`. Adopts **outcome** (`family.capability.outcome`). op: "yes, i couldn't remeber it. / req catalog (family.capability.outcome, feature pack, work pack (OBPI renamed), release pack".
- **T22** `:224-233`, `## decision · a feature pack lists catalog outcomes, plus the story`. Defines **feature pack**: "A feature pack holds two things: a list of outcomes already in the REQ catalog, and the story of why they belong together and the value they bring." op: "it lists outcomes from the catalog, plus the story - it is my ability to recover what was useful about my mADRs".
- **T23** `:235-246`, `## decision · an outcome sits in at most one feature pack, for now`.
  - Original: "The feature pack is the mADR's successor, as the work pack is the OBPI's."
  - "*Amended 2026-11-03* [...]: the work package succeeds the mADR, the work order succeeds the OBPI, and the feature package is the epic, succeeding no earlier record."
  - op: "yes, at most one for now - this the successor to the madr and the work pack is the successor to the obpi".
- **T24** `:248-259`, `## decision · prerequisites are outcome-to-outcome `depends_on` edges, never a feature-pack field`. Defines **prerequisite** as a `depends_on` edge. op: "yes, it matches". (borderline)
- **T25** `:274-279`, `## decision · the four are a loosening and renaming of the old system, not a greenfield`. op: "this is a loosening/renaming of the old systems, not abandonment or greenfield". (borderline: a naming principle)
- **T26** `:281-293`, `## decision · the pool stays as intentions until brought down`. Keeps **pool** and **intentions**: "The pool is unchanged: intentions (`docs/design/adr/pool/`, per the ruling of 2026-10-25) [...]". op: "yes, the pool stays as intentions until brought down [...]".
- **T27** `:295-307`, `## decision · the four's names are full words; "pack" was shorthand`.
  - Adopts **requirements catalog**, **feature package**, **work package** and **release package**.
  - "REQ catalog", "feature pack", "work pack" and "release pack" are ruled shortenings, not renames.
  - Ruling: "*Work package* and *release package* are canon's names unchanged; the only new name is *feature package*."
  - op: "no, those were shortenings (surprised I need to be this pedantic): requirements catalog (family.capability.outcome), feature package, work package, release package."
  - Dated after the sign-off (inf. 2026-10-30).
- **T28** `:328`, Disposition row 6. Not adopted: "the model and configuration bill, kit and phantom; the pitch; the Minimum Marketable Feature and architectural element; the theme; the WBS planning package". op: "not really".
- The view `four-records/review.md:48-59` restates the standings and holds no authority.

### subagent-folding.md (opened 2026-10-27)
- **T29** `:384-397` (Q6) and `:424-438` (Q6b). Headings: `## decision · the admission test is a declared, validator-witnessed field per role` and `## decision · the field lives in roles.py; produces is the return contract`.
  - Adopts **`isolates`** and keeps **`produces`**. *`returns`*, ruled at Q6, is not coined.
  - Ruling: "This supersedes Q6's placement; [...] The ruled name `returns` is not coined: the source's own term `produces` is kept."
  - op: "A — roles.py: add isolates beside the existing ArtifactContract (produces is the returns); the validator reads roles.py."
- **T30** `:185-202`, `## decision · "divide by context" is an admission test for new roles; existing roles wait on measurement`. op: "C — adopt it as the admission test for new subagent roles; measure before touching existing roles." (borderline)
- **T31** `:258-274`, `## decision · the measurement instrument is a paired-run differential on probe tasks`. op: "A — a paired-run differential instrument on probe tasks in throwaway worktrees, graded by gzkit's own gates, each arm run at least twice." (borderline)

### renewing-vows.md (run 2026-10-05 to 2026-10-10)
- **T32** `:1865-1869`, `## decision · the run opens from staged material; slug `renewing-vows``. Adopts **renewing-vows**: "*Avoid* `sortie-model` [...]". op: 'We are renewing our vows with this stuff'. "Closed 2026-10-07 by fact" (`:5092-5094`). (borderline: the run's slug)
- **T33** `:1927-1932`, `## decision · the combat register stands at full strength`. Withdraws a civil softening: "Softening withdrawn; combat assessment, weaponeering, tasking and the rest are used at their JP 3-60 strength." op: 'have you not seen how many curses I have invected into the insights and ledger?'. Dated 2026-10-05 (inf.).
- **T34** `:1934-1986`, `## decision · placement is the apex, not a sidecar`.
  - Seats the **concept of operations**: "**Ruled 2026-10-07: under the constitution, above the PRD.**"
  - "*Avoid* "apex" unqualified: it reads as root, which canon refuses. *Avoid* "sidecar": in the campaign plan's register it means advisory and non-steering."
  - op: 'Under constitution, above PRD (Recommended)'.
  - Superseded by T45 (see § 3).
- **T35** `:2015-2023`, `## decision · general orders exist and are tiny`. Adopts **general orders**. op: 'A, general orders exist and tiny - raise effort. [...]'. Dated 2026-10-05 (inf.). Later text says "standing orders" (see § 3).
- **T36** `:2031-2042` (name settled at `:1034-1038`), `## decision · weaponeering: the REQ kind fixes the sortie set, with evidence-cited subtraction and free addition`.
  - Adopts **weaponeering**: "**Weaponeering is the right name for the rule this record gave it.**"
  - *allocation* was considered at `:985-990`.
  - op: 'A with evidence-cited subtraction and free addition'.
- **T37** `:2056-2060`, `## decision · the tasking order is an L2 ledger event`. Adopts **tasking order**, **mission card** and **sortie matrix**. op: '4. A'. Dated 2026-10-05 (inf.).
- **T38** `:2064-2093`, `## decision · ultimate nomenclature for the artifact ladder`.
  - Ruling: "Change proposal (`ECP-<slug>`) for the pool; engineering order (`EO-0.35.0-<slug>`) for the feature bundle the "(m)ADR" was standing in for; work package (`WP-0.35.0-10-<slug>`) for the OBPI; task card (keep `TASK-`); ADR reserved for architecture decisions (`ADR-<n>`), [...] block for the release."
  - op: 'A'. Dated 2026-10-05.
  - Later superseded in part (see § 3).
- **T39** `:2095-2149`, `## decision · ultimate nomenclature, the rest (terms held here until the glossary home is named)`.
  - A 47-row mapping table (`:2102-2148`), "kept as it was ruled and staged" (`:2173`), with dated corrections at `:2172-2205` (2026-10-08).
  - Rows stated as ruled: lane unchanged, integrity level, full operational capability and initial operational capability (all ruled 2026-10-07).
  - Whether the remaining rows were ruled is UNCERTAIN; final dispositions are at T60.
- **T40** `:2207-2262`, `## decision · the consequence bands are a second axis beside lane, proposed only`.
  - Adopts **integrity level**.
  - Rejects *assurance level*, *consequence band*, *severity* for the scale, *assurance/integrity level* for lane, and the bare word *integrity*.
  - Ruling: "**The name, ruled 2026-10-07: integrity level.** [...] Operator selection, verbatim: 'Integrity level (Recommended)'."
- **T41** `:2295-2297`, `## decision · a chore run is a ledger event; a chore finding is not`. Adopts **maintenance record entry** and rejects *logbook*: "**Term (agent proposal, held here until the glossary home is named):** *maintenance record entry* [...] *Avoid* "logbook"". Dated 2026-10-07. Agent-proposed; no operator ruling on the word is recorded.
- **T42** `:2331-2380`, `## decision · the method is a battle rhythm (staged as an agent proposal; ruled 2026-10-07)`.
  - Adopts two slower tiers, the plan republish and the maintenance visit.
  - "*Avoid* "weekly" and "each week" for either tier. *Avoid* "the account" for the handoff."
  - op: 'Two slower tiers, signal-triggered (Recommended)'.
  - Whether the name "battle rhythm" was itself ruled is UNCERTAIN (`:979-984`).
- **T43** `:2382-2422`, `## decision · the IOC set (staged as an agent proposal; ruled 2026-10-07)`.
  - Ruling: "**Ruled 2026-10-07: IOC is a waypoint before 1.0.** [...] 'A waypoint before 1.0 (Recommended)'."
  - "*Avoid* "IOC" for 1.0. *Avoid* "post-IOC by default"."
- **T44** `:2594-2614`, `## decision · the core model, mapped from the two cycles (proposed by the agent; its shape ruled 2026-10-08)`. "**The three airlock roles are crew positions** [...] They stay gzkit's own words". op: 'i want both'. (borderline)
- **T45** `:2666-2721`, `## decision · one binding doctrine: the command doctrine and this run's model are merged`.
  - Ruling: "**One doctrine.** [...] There is no separate concept of operations"; "**The placement ruling of 2026-10-07 is superseded** as far as it made the concept of operations a document of its own."
  - op: "2. incorporate and merge/subsume, I am in search of binding/bounding doctrine [...]".
  - Dated 2026-10-08.
- **T46** `:1544-1549`, `## source · four FAA circulars supplied by the operator 2026-10-08`. **work package** has one sense: "the operator asked, verbatim, 'work package: does it really have two meanings?', and on rereading it does not." (borderline)
- **T47** `:3092-3132`, `## decision · position, role and crew (operator, 2026-10-08)`.
  - Defines **Position**, **Role** and **Crew**, "held here until the glossary's home is named" (`:3102-3103`).
  - op: "the position is an obligation and a role to fulfill the obligation, the crew is the actor implementing within the bounds and auspices of that role."
- **T48** `:3134-3162`, `## decision · Article 3's title is to be amended: an agent is crew (operator, 2026-10-08)`.
  - Ruling: "**Ruled.** An agent is crew. The title of Article 3 is to be amended."
  - Retires the title "The model is a crew resource, not a crew member".
  - op: 'a'. The retitle was ratified 2026-10-10 (`:4455-4456`).
- **T49** `:3164-3219`, `## decision · the operator holds positions and is a prime decider, both`. **prime decider**. op: "again A + B are true [...] i am also a prime decider as well". (borderline)
- **T50** `:3221-3279`, `## decision · the operator is commander and captain, and is not crew; the agent is crew (operator, 2026-10-08)`.
  - Adopts **commander**, **captain** and **crew**, and rejects *crew* for the operator.
  - op: "i am commander and shape intent, i am not crew, but i am captain, you are crew".
  - Commissions: "the names commander, captain and crew, for the merged doctrine and the glossary" (`:3278-3279`).
- **T51** `:3283-3304`, `## decision · the session's position stands as put; [...] (operator, 2026-10-08)`. Uses **operations centre** for the orchestrating session's position, and "guides and roles to follow". (borderline)
- **T52** `:3331-3350`, `## decision · phases, stages and positions: the statement is "a good start" (operator, 2026-10-09)`.
  - Ruling: "4. A stage is a span of the work with its witnesses. A position is an obligation and a role inside it [...]"; "**Ruled, as far as the words go.**"
  - op: "i think ths is a good stsrt".
- **T53** `:3431-3503`, `## decision · a force has doctrine, assets and abilities, and a campaign focuses them (operator, 2026-10-09)`. "Five terms, held here until the glossary's home is named: force, doctrine, assets (table of organization and equipment), abilities, campaign." op: "[...] a force has doctrine, assets (ToE), and abilities. a campaign focuses these abilities for specified goals. [...]".
- **T54** `:3518-3523`, `## decision · the two concepts of command are brought together; [...] (operator, 2026-10-09)`. Defines **Magna Carta**: "**The Magna Carta is "a campaign to focus the progression of gzkit to a stable release state."**"
- **T55** `:4063-4066`, `## decision · gzkit is built with a released gzkit (operator, 2026-10-10; frontier item 22)`. Adopts **governor** and **product**: "The governor is the last release; the working tree is product." op: 'C'. (borderline)
- **T56** `:4096-4113`, `## decision · the joined statement of command stands, in seven lines (operator, 2026-10-10)`. "2. Command reaches the work only as orders the harness carries: standing orders for every position, a tasking order for one work package. [...]" op: 'it stands, add the seventh'.
- **T57** `:4363-4387`, `## decision · item 14 stands: the core model's three seams (operator, 2026-10-10)`. "the names "mission planning", "ordnance delivery" and "BDA" stand as the crew's." op: 'it stands, item 15'.
- **T58** `:4389-4411`, `## decision · item 15 stands: the constitution and the articles (operator, 2026-10-10)`.
  - Ruling: "The constitution is the doctrine's Part I ratified as the root [...] the small-constitution draft of 2026-10-07 is withdrawn in full."
  - "The glossary's *put* on "constitution" is lifted".
- **T59** `:2797-2801`, `## decision · the two paid standards are not bought`. Scopes **letter check**: "[...] and "letter check" as anything but the operator's own practice layered on scheduled maintenance tasks." Dated 2026-10-08.
- **T60** `:4413-4434`, `## decision · item 13 stands: the names in doubt are kept, dropped or renamed (operator, 2026-10-10)`.
  - Kept: "Kept as gzkit's own terms, never cited as doctrine: letter check; squawk; loadout; interlocks; custody; change proposal; block."
  - Dropped: "Dropped: "watch" and "duty officer"; "hazard log"; "gates → objectives"; "pilot", "assessor" and "briefer" for any agent role."
  - Renamed: "Renamed: the prioritised target list is **the campaign order**; the chore registry's name is **the maintenance schedule** [...]".
  - "The *Avoid* list of the glossary gains: watch, duty officer, hazard log, objectives (for gates), pilot (for an agent)."
  - op: 'it stands, then git sync'.
- **T61** `:1883-1898`, `:4329-4334`, `## decision · effort rides on the agent definition, not the dispatch call`. Corrects the effort value *light* to `low`: "the Do Not list corrected from `light` to `low`." (borderline: a parameter value)
- **T62** `:5043`, Disposition row 6. "Withdrawn on 2026-10-07, each in its decision entry: assurance level as the lane criterion; the concept of operations as a new root above the constitution; [...] a shortened 1.0 set under the name IOC; a handoff replaced by "the account"." (borderline: a restatement)

### renewing-vows/ subfolder (doctrine-merge.md Part 0 ratified 2026-10-10, except its "The names" glossary table, which is "held here until the DDD run names its home", `:72`, `:364`)
- **T63** `doctrine-merge.md:106-109`, `## Terms`. **Commander** and **Captain**: "The operator is both and is not crew." Ratified form of T50.
- **T64** `:110-115`, `## Terms`. **Position**, **Role** and **Crew**: "Every agent is crew, the orchestrating session included." Ratified form of T47.
- **T65** `:116-120`, `## Terms`. **Force**, **Doctrine** and **Campaign**: "the Magna Carta is gzkit's." Ratified form of T53.
- **T66** `:121-122`, `## Terms`. "**Order.** How command reaches the work: a standing order binds every position; a tasking order binds one work package and carries the role's auspices."
- **T67** `:123-129`, `## Terms`. **Release**: "The captain's signature on what ships; in gzkit, Gate 5 attestation, which is return to service."
  - "*Amended 2026-11-03* [...] Gate 5 attests each work or repair order's work; **return to service** is the operator's separate act at the return to service package's close". op: "Option A".
- **T68** `:130-140`, `## Terms`. **Safe mode**, **Harbor pilot**, **Harbor**, **Drydock**, **Sea trial**, **Seaworthy**, **Handback**, **Voyage**, **Pilotage chart** and **passage log**. op: 'keep these metaphor entrenched in canon, this won't be the last time we need to reach for this approach'. Dated 2026-10-15 and 2026-10-16.
- **T69** `:140-142`, `## Terms`. "The labor unit under safe mode is the **work package** of the ladder, [...] the term "work order" was retired on 2026-10-16 (verbatim: 'retire it, work package everywhere')." `[#1421: work order]` This is the retirement #1421 cites. Reversed by T207 (see § 3).
- **T70** `:146-153`, `## Terms`. **Release Package**. op: 'adrs are not releases'; 'Release Package it is'. Dated 2026-10-16.
- **T71** `:155-162`, `## Article 3, title amended, [...] (ruled 2026-10-10)`. Candidate title: "**"The model is crew, never in command.""**
- **T72** `:196-197`, `## The rhythm (candidate, [...] 2026-10-10)`. Tier names **session tier**, **republish tier** and **maintenance tier**. "*Avoid* "weekly" and "each week" for any tier; *avoid* "the account" for the handoff."
- **T73** `:218-220`. **named maintenance visit**: "one named maintenance visit, a scheduled work package of the operator's own design (AC 120-16G § 6-1)."
- **T74** `:259-265`. "**The IOC waypoint** (ruled 2026-10-07: 'A waypoint before 1.0'). [...] 1.0 is full operational capability".
- **T75** `:266-268`. "**The governor is the last release** (ruled 2026-10-10, frontier item 22: 'C')."
- **T76** `:287-306`, `## The weaponeering rule (candidate rule file, [...])`. **weaponeering**; the rule body also uses "constraints sortie" and "documentary sortie". (borderline)
- **T77** `:373-378`, glossary rows "Command":
  - "| Command | the operator | commander; captain | ruled 2026-10-08 |"
  - also crew, position/role, "the force's doctrine", "the campaign" and "the governor", each with its ruling date.
- **T78** `:380`, `:450-455`, Item 15. "**The constitution is the doctrine's Part I ratified as the root** [...] No separate constitution is drafted." op: 'it stands'.
- **T79** `:383`, `:471-473`. Renames **the campaign order**: "| | sequenced campaign items | the campaign order | ruled 2026-10-10; JP 3-60's prioritised target list is not a firing order, so the name is dropped |".
- **T80** `:390-391`, `:468-469`. Uses **operations centre**; "*dropped*: duty officer | ruled 2026-10-10; no text carries it".
- **T81** `:395`. "| | the tasking order | tasking order; the captain's brief | ruled 2026-10-05; June worklist item 1 |"
- **T82** `:396`, `:444-448`, Item 14. "combat assessment: BDA, MEA, reattack"; "**Munitions effectiveness is owned by the assessment position (BDA) as its second output**".
- **T83** `:402`. "| | session | *dropped*: "watch" | ruled 2026-10-10; the orders' noun is the position |"
- **T84** `:405`. The eight crew roles: "mission planning, mission constraints, target planning, infiltration, ordnance delivery, exfiltration, decontamination, BDA". Ruled 2026-10-08.
- **T85** `:406`, `:470-471`. "| | implementer, reviewers | *dropped*: pilot flying, pilot monitoring, assessor, briefer | [...]"
- **T86** `:467`, Item 13. "Keep as gzkit's own terms, not cited as doctrine: letter check; squawk; loadout; interlocks; custody; change proposal; block."
- **T87** `:410`, `:473-474`. Adopts **the maintenance schedule**: ""maintenance planning document" for the chore registry to **the maintenance schedule** (AC 120-16G's term), with the MPD cited only as the reference document it is."
- **T88** `:416`. "| | a chore run | maintenance record entry | sourced: 14 CFR § 43.9(a); ruled 2026-10-07 as a ledger event |"
- **T89** `:418`. "| | failure-mode taxonomy | failure-mode taxonomy (*dropped*: hazard log) | ruled 2026-10-10; nowhere in Title 14 |"
- **T90** `:422`. "| Assurance | lane | lane | ruled 2026-10-07, unchanged |"
- **T91** `:423`. "| | consequence bands | integrity level | ruled 2026-10-07; IEEE 1012-2024 cl. 5 |"
- **T92** `:424`. "| | gates | gates (*dropped*: objectives) | ruled 2026-10-10; the operator's constraint of 2026-09-22 |"
- **T93** `:428`. "| | rules | standing orders | ruled by line 2 of the statement |"
- **T94** `:431-432`. "| Fielding | 1.0 | full operational capability | ruled 2026-10-07; sourced: DAU Glossary |", plus the initial operational capability row.
- **T95** `:435`, "The ladder". "ruled 2026-10-05; "work package" and "task card" sourced (AC 120-16G), "engineering order" a term, "change proposal" and "block" in no landed source; migration at 1.0".
- **T96** `:439-443`, Item 14. "**Ordnance delivery is red then green, two sorties by one position.**"
- **T97** `:460-461`, Item 15. "**Relief of position needs no new article.**" (borderline)
- **T98** `:617-628`, `## 2. Phases, stages and positions (the statement of 2026-10-08, "a good start")`. Defines stage and position (the same text as T52).
- **T99** `identifier-migration-program.md:13-20`, `## What is migrated, as ruled`.
  - Rows: "| pool ADR | change proposal | `ECP-<slug>` | ruled; [...]", "| feature ADR, the "(m)ADR" | engineering order | `EO-<semver>-<slug>` |", "| OBPI | work package | `WP-<NN>-<slug>` | ruled; [...] re-ruled 2026-10-18, no version in the id", "| TASK | task card | `TASK-…` kept |", "| release | block | no identifier |".
  - op: 'A'.
- **T100** `identifier-migration-program.md:64-68`. "*(Amended 2026-11-08, for ADRs only: [...] New decisions take sequential `ADR-<n>` ids [...])*" (borderline)
- **T101** `identifier-migration-program.md:100`, `:112-113`. ""block" and "change proposal" have no landed source and are gzkit's own words." (borderline)
- **T102** `maintenance-visit-advice.md:24-26`. Defines **chore**: "The operator named this on 2026-10-05 ('chore is level A-D airframe checks (still mx)')".
- **T103** `maintenance-visit-advice.md:60-63`. "a visit is a scheduled work package (FAA AC 120-16G § 6-1) [...]; "letter check" is the operator's own name for it and is used here as the operator's label, not as a term with a source." (advice)
- **T104** `where-things-stand-2026-10-11.md:120-121`. "(Done 2026-10-11 on the operator's word, "direct fix 1187".) Root `AGENTS.md` names the doctrine as the constitution again". (borderline)
- **T105** `where-things-stand-2026-10-11.md:53-57`. Defines **per-change gate** and retires `--fast`: "Plain `gz check` is now the per-change gate: [...] The `--fast` flag is retired." (borderline)
- Views `renewing-vows/review.md:35-39` and `:124-140` restate these entries and are not counted.

### contractor-kit.md (2026-10-25 to 2026-10-28; most entries are dated by inference from source read dates)
- **T106** `:113-122`, `## decision · a contractor is a runtime-driven session that dispatches each act`. Defines **contractor**. op: "c". (borderline)
- **T107** `:22-26`, `:95-101`, `## decision · the contractor kit is specified before any contractor launches`. Adopts **contractor kit**. op: "A and we had better talk about it THOROUGHLY." Dated 2026-10-25.
- **T108** `:181-184`, `## decision · MRO is the frame the contractor kit borrows from`. "any further MRO name waits for its source." op: "yes, to MRO". (borderline)
- **T109** `:304-312`, `## decision · three personas: repairer, inspector, restorer`.
  - "Terms, held here until the glossary has a home: **repairer** (the drydock contractor), **inspector**, **restorer** (the restoration contractor) — the operator's words."
  - op: "repairer, inspector, restorer".
  - `[#1421]` Later retired at T125.
- **T110** `:314-320`, `## decision · the compliance register takes the lockout/tags-plus log as its model`. op: "this is PERFECT". Corrected at `:836-839`.
- **T111** `:425-436`, `## decision · the repair order's specification is a job order, changed only by the operator's change order`. Adopts **job order** and **change order**. op: "A". *job order* is superseded at T121.
- **T112** `:485-503`, `:528-530`, `## decision · the coordinator is a new role; [...]`. Adopts **coordinator**: "Term held: the texts say *coordinator* and *person directly in charge*; "orchestrator" collides with the `pipeline-orchestrator` persona." op: "[...] So, the coordinator is a new orchestration role."
- **T113** `:589-603`, `## decision · the text's own term wherever one exists`. A naming policy: "A the text's term wherever one exists, the operator's words kept only where the texts have none (*repairer*, *restorer*), each departure recorded with its rejected synonym, contested terms ruled singly; [...] Operator: *"A"*." The "Terms held by this rule until the glossary has a home:" list is at `:597`.
- **T114** `:633-654`, `:665-679`. Adopts **dock trial** per job order, and redefines **sea trial** as the exit gate in two forms: "Best: a fresh project on the released wheel running one work package end to end. Better: an increment of real work in gzkit itself [...]". op: "A".
- **T115** `:805-843`, `## decision · three records: the lockout log, the maintenance record, the punch list`. Adopts **lockout log**, **maintenance record** and **punch list** as records, replacing the single compliance register. op: "A. and that matters because mx/drydock [...] DOES require that lockout concept. [...]". `[#1421: punch list]` Later superseded by T117 and T127.
- **T116** `:1045-1053`, `## decision · a scoped register: maintenance vocabulary inside the hangar, Part 0 for the force`.
  - Ruling: "D inside the hangar and drydock the maintenance vocabulary governs, Part 0 governs the force, one recorded crosswalk binds them row by row and is canon. [...] Operator: *"D, yes."*"
  - Commissions: "the crosswalk as canon beside Part 0 (its home is the glossary's, unsettled until the DDD-discipline run names it; held in this record until then)."
- **T117** `:1082-1094`, `## decision · the isolation is the Navy's tag-out`. Adopts **tag-out**, **tag-out log**, **line items**, **Danger** and **Caution** tags, and the **Authorizing Officer** duty: "Amends the names in questions 6, 19 and 20 (lockout → tag-out; lockout log → tag-out log); their substance stands." op: "A".
- **T118** `:1142-1149`, `## decision · the vocabulary matrix is rebuilt from a deep read before any further term is ruled`. A term-source directive. op: "[...] come up with a matrix that favors the more formal naval/aviation terms [...]". Dated 2026-10-25.
- **T119** `:1243-1274`, `## decision · a work package bundles its formal work package and its objective quality evidence`. Adopts **work package** as the bundle, **formal work package (FWP)** and **objective quality evidence (OQE)**. op: "okay, A. Looking at the matrix, that appears to be the strongest?"
- **T120** `:1276-1282`, `## decision · every work package is a controlled work package from opening`. Adopts **controlled work package** ("CWP = FWP + OQE"). op: "yes to your correction".
- **T121** `:1291-1329`, `## decision · the change ladder: pen and ink, change order, attachment, supplement`.
  - Adopts **pen and ink**, **change order**, **attachment** and **supplement**.
  - "*Revision* stays the REQ's word."
  - "*job order*, held since question 10, is superseded as gzkit's name and stays only as DFARS's term in the crosswalk."
  - op: "B avoids collision and fits".
- **T122** `:1366-1394`, `## decision · alteration and departure from specification, both against the package's own spec`. Adopts **alteration**, **configuration change** and **departure from specification (DFS)** (deviation or waiver). op: "okay, A is it - make sure the agents/personas/skills are well-versed in these details".
- **T123** `:1408-1410`, `## source · the operator on persona obligations, [...]`. "A persona carries its position's expectations and obligations [...]. It does not carry the vocabulary at large." (borderline)
- **T124** `:1458-1490`, `## decision · one craftsman persona fills two positions: repair and restoration`. Adopts **craftsman**, the **repair** and **restoration** positions, **repair activity** and **Ship's Force**. op: "A".
- **T125** `:1485-1486`, same entry. "*Repairer* and *restorer* are retired as role names. *Restoration activity* is not adopted, and *Ship's Force* is the restoring side." `[#1421: repairer, restorer]`
- **T126** `:1492-1512`, `## decision · the inspector is the Quality Assurance Inspector`. Adopts **Quality Assurance Inspector (QAI)**; plain *inspector* and *Required inspection inspector* were not taken. op: "A".
- **T127** `:1514-1534`, `## decision · the human is the operator, and always the commander`.
  - "Inside the hangar and drydock the human is **the operator**, `g0`, and is always the **commander**. No maintenance title is adopted for the human. *Commanding Officer* [...], *operational commander* [...] and *Contracting Officer* [...] are recorded in the crosswalk as other texts' names for that standing. *Contracting Officer*, held since question 13, is withdrawn."
  - op: "[...] The human, in gzkit, is always the commander".
- **T128** `:1536-1563`, `## decision · the punch list becomes the list of discrepancies`.
  - Ruling: "**B′.** A **list of discrepancies**: one line per discrepancy, graded *blocks return to service* or *due by a named event*, cleared with its evidence. [...] The contract's § Punch list is renamed on the operator's word."
  - op: "B and C seem pretty identical"; "B′".
  - Dated 2026-10-25 (stated at `:3207`). `[#1421: punch list]`
- **T129** `:1667-1694`, `## decision · surveillance: a stop request from outside the chain becomes a runtime hold`. "The term is the text's own: **surveillance**, and the one who performs it is the **surveillant**." op: "A: request becomes hold (Recommended)". Dated 2026-10-26 (inf.).
- **T130** `:1769-1795`, `## decision · a stop is a recorded event, routed by its trigger [...]`. "The term is the text's own: **stop work**." op: "A: routed by trigger (Recommended)".
- **T131** `:1830-1866`, `## decision · the affected parties, named by the operator`.
  - Adopts **affected party**, which departs from OSHA's *affected employee*.
  - op: "affected parties aee: the operator, plus all gzkit (or adopting system's) agents, control surfaces and rules designed to enforce system behavior, and, when applicable, all end users of an adopting system."
- **T132** `:1907-1919`, `## decision · every control carries a mode contract; [...]`. Adopts **mode contract** with the mode signals "**safe mode, standby, lockout**". op: "this is reaaly design by contract [...]". Amended by T133.
- **T133** `:1969-1991`, `## decision · the mode contract is honored at the place of call, not inside the control`. Adopts **place of call**; corrects "adjusts its own behavior". (borderline)
- **T134** `:2057-2092`, `## decision · the mode contract is a Minimum Equipment List with Meyer's levels`. "**Terms.** *Minimum Equipment List* is the text's term, and gzkit's list takes it. *(M) procedure*, *(O) procedure*, *placard*, *deactivation* and *inoperative* are AC 91-67's [...]. *Level* is Meyer's word for the setting." op: "A: MEL with Meyer levels (Recommended)".
- **T135** `:2241-2269`, `## decision · built-in self-test reports suitability for function; standby is safe mode's command to reduce compliance`.
  - "**Standby** is safe mode's command to modules to **reduce their level of operational compliance** [...] option A (standby as the condition itself) is not taken."
  - "*Built-in self-test* is the operator's term. [...] *Suitability for function* is the operator's phrase." BITE is unsourced and not relied on.
- **T136** `:2352-2374`, `## decision · a factory floor condition: provisions built in, held disabled during assembly`. "*Factory floor* stays the operator's term until a construction-period source is read." Amended by T138.
- **T137** `:2414-2440`, `## decision · three tiers of check: craftsman verification, second person, inspection`. "In gzkit, *verification* is the (V) tier and *inspection* is the (I) tier." op: "A: three tiers (Recommended)". Dated 2026-10-26.
- **T138** `:2461-2480`, `## decision · one non-operational condition; each control carries accepted-and-lowered or not-yet-accepted`. Adopts **accepted and lowered** and **not yet accepted**: "The factory floor is no longer a value of the signal." Assembly mode was not taken.
- **T139** `:2737-2767`, `## decision · one condition with a standby level commanded at entry: hangar or drydock`.
  - "*Hangar* is the standing-maintenance level [...] *Drydock* is the drastic level"
  - "*Safe mode* remains the name of the condition-at-drydock".
  - op: "A". Dated 2026-10-27 (inf.). Reversed by T204.
- **T140** `:2861-2876`, `## decision · suitable for function: the latest self-test passed within the entry's declared interval`. "*Inoperative* takes AC 91-67 ¶ 6k's sense". op: "A".
- **T141** `:2899-2913`, `## decision · B1: [...]`. "**contract** stays the term (ratified 2026-10-15)." op: "A".
- **T142** `:2915-2931`, `## decision · B11: the work package log, [...]`. Adopts **work package log**: "**register** is retired inside the hangar for this record." op: "A".
- **T143** `:2933-2949`, `## decision · C1: [...]`. "**initiated** keeps its ruled sense (RO-5 ruling 5). **commencement of work** is added as the coordinator's term." op: "A".
- **T144** `:2951-2968`, `## decision · C5: rework is the repair activity's repeat; buy-back is the inspector's reinspection`. Adopts **rework** and **buy-back**: "**fix cycle** is retired for this record." op: "A".
- **T145** `:2970-2991`, `## decision · C10: final inspection and acceptance, then closed; closeout stays with the release`.
  - "**closeout** names the release-level act alone. The matrix's *closeout review* is not taken, so the package and the release share no word."
  - op: "b". `[#1421: closeout review]`
- **T146** `:2993-3016`, `## decision · C11: shift turnover, a named act the handoff carries`. "**handoff** keeps its name and subject. The Part 0 candidate *position relief briefing* is not taken." op: "a".
- **T147** `:3018-3040`, `## decision · C12: the handback takes the form of a transfer of custody`. "**handback** keeps its name. **transfer of custody** names its form." op: "A".
- **T148** `:3042-3057`, `## decision · C13: [...]`. "**drydock** is kept (Part 0, ratified). *Availability* is not taken: Volume V never defines it." No operator words quoted for the term. `[#1421: availability]`
- **T149** `:3059-3082`, `## decision · B12: the GitHub issue's role is a problem report, with AC 00-71's states`. Adopts **problem report** with the states **recorded, classified, resolved, closed**: "**GHI** and **write-up** are kept." op: "A".
- **T150** `:3140-3166`, `## decision · the vibe-coded audit chore is a signature catalogue`. Adopts **signature catalogue**. op: "A". (borderline)
- **T151** `:3204-3214`, `## decision · correction: the C12 entry uses a retired term`. "Matrix row B8 retired the term on 2026-10-25 (*"B′"*; *punch list* retired, unsourced) for **list of discrepancies**". `[#1421]`
- **T152** `:3216-3232`, `## decision · row 6, no action: [...]`. "*Position relief briefing* is not taken"; "*Problem report* is not adopted as a rename". Dated 2026-10-27.
- **T153** `:3258-3277`, `## decision · a self-test is accepted only on a red witness, inspected at restoration`. "**Not yet accepted** becomes **accepted** on two things: the self-test passing, and its red witness inspected." op: "A". (borderline)
- **T154** `:3340-3346`, `## decision · the maintenance discipline is the drydock's own; safe mode suspends canon, not it`. Defines "**Safe mode suspends canon** [...] It **does not suspend the maintenance discipline**". Dated 2026-10-28. (borderline)
- **T155** `contractor-kit/vocabulary-matrix.md:36`, row A2 (relays Part 0). "**approval for return to service**, bounded *"only for the work performed"*" | "ruled (Part 0)".
- **T156** `vocabulary-matrix.md:66`, row C2. "the tag-out line item **issued**, then **hanging**" | "ruled". UNCERTAIN: the reading track did not locate its record entry.
- **T157** `vocabulary-matrix.md:70`, row C6. "**countermand**, by the operator alone" | "ruled; sourced." Record entry not located.
- **T158** `vocabulary-matrix.md:71`, row C7. "**work complete**, **clearance authorized**, **cleared**, **tags removed**" | "ruled". Record entry not located.
- **T159** `vocabulary-matrix.md:73`, row C9. "**sea trial**" | "ruled; the Part 0 amendment is commissioned". Covers Part 0's "One work package run on a fresh install of the released wheel."
- The matrix states its own standing: "A view drafted by the agent. It holds no authority and rules nothing." (`vocabulary-matrix.md:7`). Its other rows relay T112–T149: A1→T127, A3→T112, A4/A6→T124/T125, A5→T126, A7→T131, A8→T129, B1→T141, B2–B4→T119/T120, B5 task card "ruled (2026-10-05)" →T38, B6→T117, B7→T115, B8→T128, B9→T122, B10→T121, B11→T142, B12→T149, C1→T143, C3→T137, C4→T130, C5→T144, C8→T114, C10→T145, C11→T146, C12→T147, C13→T148, C14 (no change; suspension and reinstatement noted).
- The view `contractor-kit/review.md:117-136` lists names by standing. Its "Contradicted and retired" line (`:131-134`) reads: "*punch list* (B8); *job order* as gzkit's name, [...]; *lockout* and *lockout log* (tag-out); *register* inside the hangar (B11); *fix cycle* (C5); *closeout review* (C10); *position relief briefing* (C11); a separate factory floor value of the signal." `:125` adds "(rejected: *orchestrator*)". It holds no authority.

### repair-work-organization.md (opened 2026-11-02; the review walk is 2026-11-03)
- **T160** `:128-132`, `## decision · the repair strata: the repair package at RO level, the repair order at tranche level, the task at act level`.
  - Ruling: "**A** repair package is what RO-14 is today, the reason and scope; repair order is what a tranche is today, an ordered set of tasks toward that reason; task is what an act is today; [...] cost, `RO-n` becomes a misnomer and *tranche* and *act* retire. [...] Operator selected **"Package at RO level (Recommended)"**."
  - Also: "This corrects the sentence in RO-5 ruling 1, *"A repair order is a work package"*".
  - Dated 2026-11-02 (inf.). `[#1421: tranche, act]` This is the strata ruling #1421 cites.
- **T161** `:176-187`, `## decision · four levels on both sides: package, order, task beneath a why`.
  - Level labels: Why, Grouping, Marriage of REQ to task, Action. Both sides run package, order, task.
  - op: "yes, that's the structure".
  - "The word *work order* returns at this level, reversing its retirement of 2026-10-16 on the operator's structure." `[#1421: work order]`
- **T162** `:197`, an annotation in `## source · the operator: the out-of-service package, and the gate against the hangar`. "The Navy's working word is *availability*, which Volume V uses and never defines, read and not taken at C13. *Out-of-service package* is held as the operator's own term, provisional." Dated 2026-11-02. `[#1421: availability]` (the provisional name was withdrawn at T164)
- **T163** `:199-205`, `## decision · out of service means the MX marker is open; [...]`.
  - "*on the line* is the operator's word for that state. The MX marker's open and closed are *out of service* and *return to service*."
  - op: "yes, out of service means the marker is open is also very strong, [...]".
- **T164** `:257-266`, `## decision · the top row is the feature package and the return to service package; out of service is a flag`.
  - "The plan held while in that state is the **return to service package**, the repair side's peer of the feature package. *Out-of-service package* is withdrawn."
  - op: "[...] it should be called a return to service package. [...] So out of service is a flag. [...]".
- **T165** `:223-233`, `## decision · hangar and drydock are synonyms; the commands stay `gz mx`; one depth, not two`. "*Hangar* and *drydock* are synonyms for the out-of-service place. `gz mx` keeps its name. [...] This reverses *one condition with a standby level commanded at entry: hangar or drydock* (2026-10-27) on its two values." op: "These are synonyms for sure, so option A, but I'm not really convinced about two depths [...]".
- **T166** `:237-239`, `## decision · the alarm test decides between the line and out of service`. Defines **the alarm test**. op: "the alarm test decides, and I like it, [...]". (borderline)
- **T167** `:343-355`, `## decision · gzkit adopts four check levels, by what the work needs`. Adopts check levels **A, B, C, D**, plus **Line** and **Heavy maintenance**: "Heavy maintenance and the hangar stay distinct words in the FAA's text; in gzkit, heavy work is out of service by this table." op: "yes, adopt the four levels - use the rich detail we found". The definitions were reopened at `:460`.
- **T168** `:359-365`, `## decision · the marker opens the state; each level means more disassembly [...]`. "*One depth* now reads: out of service is one state, and what is lowered within it varies by what the work needs." op: "each level means more disassembly and disconnection". (borderline; the agent's reading of the operator's words)
- **T169** `:369-373`, `## decision · a finding above a chore's level leaves the run as a problem report`. Adopts **problem report**. op: "A".
- **T170** `:375-381`, `## decision · one requirement concept, specialized by inheritance`. Adopts **base requirement**, **catalog requirement** and **repair requirement**. op: "sounds an opportunity for classic inheritance - they likely have some specialization". The names are the agent's wording.
- **T171** `:383-396`, `## decision · an order is a real record; Gate 5 stays at the package`. Makes **order** a real record; role names Coordinator, inspector and Craftsman sit in its table. op: "a". (borderline)
- **T172** `:398-402`, `## decision · `RP-n` replaces `RO-n` in live text`. Adopts **`RP-n`**; `RO-n` stays an alias. op: "A".
- **T173** `:410-417`, `## decision · the questions checked; the unit is the task, and *card* is dropped`. "Ruled: the unit of action is the **task**. *Task card* is dropped, as the operator said earlier: *"card language is superfluous but perhaps useful for measurement/tracking"*." op: "1. no [...]". (related to #1421's act→task)
- **T174** `:431-437`, `## decision · a restoring repair yields a patch; a remodel yields a minor release`. Defines **restore** and **remodel**. op: "we'd do a minor release". (borderline)
- **T175** `:455-461`, `## decision · the review's rulings: [...]`. "each level carries a standard disconnect list, the manual [...]"; "The marker is the flag: `.gzkit/mx.json`". Dated 2026-11-03.
- **T176** `:463-465`, `## decision · the correction: the work order is the OBPI's successor; packages group for cohesion`. "Under the correction the work order is the OBPI's successor, and the work package groups orders for cohesion, the job the ADR's checklist once did." op: "1. I'm saying that the WO IS the OBPI, which is a correction, [...]". Dated 2026-11-03. `[#1421: work order]`
- **T177** `:500-513`, `## decision · the work package inherits the mADR as the story; the feature package is the epic; MX work advances patches`. "the feature package is the **epic**, and the work package, the mADR's successor, is the **story**." op: "A is good, but B was good too. A wins because you elevate the feature pack to "epic" and keep the WP (mADR) as a story." Dated 2026-11-03.
- **T178** `:528-533`, `## decision · the review's level table is the canon form of the model`. Adopts the level names **Epic / Story / Order / Action** (`review.md:13-18`), with epic "*none (new)*". op: "yes, it stands; use "none (new)" the table needs to kept and associated as canon - it captures the design very well."
- **T179** `:543-550`, `## decision · a remodel revises forward into a new REQ that supersedes the prior`. Adopts **supersedes** and **revise forward**. op: "yes, A and it is cleaner and addresses the discussion of revision - we revise forward into a new req."
- **T180** `:552-557`, `## decision · return to service is the package's close, apart from each order's Gate 5`. "Return to service is the operator's act at the return to service package's close [...] Part 0's *Release* term amended so Gate 5 is not itself the return to service." op: "Option A".
- **T181** `:567-576`, `## decision · design for service gets its own R&D run`. Names **design for service**. op: "B, its own R&D run [...]". The phrase appears to be agent-coined; `review.md:67` calls it "the operator's own". UNCERTAIN.
- **T182** `:578-584`, `## decision · further research is a seventh disposition`. Adopts **further research**. op: "A, add row 7 further research". Dated 2026-11-03.
- **T183** `:595`, Disposition row 4. "*task card* to *task* | drafted and landed 2026-11-03 on the operator's go (*"row 4 is go"*) [...] contract `c415267da` (`RP-n` in live text only, operator *"A"*)".
- The view `repair-work-organization/review.md:64-70`, "Names, by standing", is the most compact statement. Its "Contradicted and retired" line (`:69`): "*act*, *tranche*; *task card*; *out-of-service package*; *hangar* and *drydock* as two standby levels; *repair order* for what RO-14 is; the work package as the OBPI's successor; *one outcome per work package*; *Gate 5 at the package*; *letter checks absent from FAA text*; *a remodel changes a REQ*; *Gate 5 is the return to service* (Part 0's *Release*)." It holds no authority.

### house-style.md (2026-11-08; signed off "Read it: fund", `:1234`)
- **T184** `:177-186`, `## decision · the house style gathers every pillar under one name; this run designs hexagonal`. Adopts **house style**. op: "What we're really going to need is something that's pretty close to a house style ." (`:15`); "All, under one name (Recommended)".
- **T185** `:264-276`, `## decision · what the project holds today is candidates, not the house style (operator correction)`. Distinguishes **candidates** from members: "[...] are **candidates**, not members. None is admitted by being present in the project."
- **T186** `:291-298`, `## decision · a candidate enters the house style by the operator's ruling, against a stated test`. op: "Your ruling, against a test (Recommended)". (borderline)
- **T187** `:1216-1225`, `## Close`, "Challenge restated". "gzkit needs a **house style**, one register of preferences, each admitted only by the operator's ruling against a stated test [...]".
- **T188** `:492-511`, `## decision · hexagonal is the whole system, not the core (operator correction)`. Redefines **boundary**: "read with *boundary* meaning this whole-system map". op: "Don't forget that not all hex architecture is core. It's the entire system. [...]".
- **T189** `:423-441`, `## decision · the pillar reaches the model three ways: [...]`. Adopts **design-time imperative**, **airlock guidance** and **chore tidyings**; *audit* is replaced by *imperative*. op: "[...] chore tidyings, chore, C-H-O-R-E, chore."
- **T190** `:541-553`, `## decision · corrections go into the drydock under RP-7; [...]`. "the machinery is carried as correction of the hexagonal directive's intent, not as enhancement; *civil rule* names when it is built, not what kind of work it is." (borderline)
- **T191** `:555-560`, `## decision · the tool table is `[tool.py-gzkit]``. Adopts `[tool.py-gzkit]`; `[tool.gzkit]` is not pursued. "Operator, by selection: *"[tool.py-gzkit]"*, against the recommendation." (borderline)
- **T192** `:845-863`, `## decision · family F4, typing, admitted whole; MAXX Astral for gzkit and every adopter`. Adopts **MAXX Astral**. op: "[...] MAXX Astral in gzkit and all of its adopters." (borderline)
- **T193** `:1017-1023`, `## decision · family F8 admitted, each item placed at its enforcement moment`. Adopts **enforcement moment**: write time, work entry, review, sweep. op: "agree, specify where each will go please".
- **T194** `:1100-1108`, `## decision · the house style lives in one data register, [...]`. Adopts **register**. op: "A register plus one page (Recommended)". (borderline)
- **T195** `:1123-1134`, `## decision · family F12, testing, admitted whole, with its fixes`. "The chore `coverage-40pct` is renamed: a name must not carry the value it checks". op: "[...] Chore should not be named as such. [...]". No replacement name is given.

### hexagonal-specification.md (2026-11-08 to 2026-11-12)
- **T196** `:638-649`, `## decision · the wiring point is named *configurator* (operator ruling)`. "Settled as a term: **configurator**. *_Avoid_: composition root, bootstrap, assembly* as names in gzkit's specification". op: "configurator is better".
- **T197** `:683-692`, `## decision · the import check is named *the dependency rules* (operator ruling)`. "Settled as a term: **the dependency rules** [...] *_Avoid_: core purity, import purity* for this check". op: "Yes, dependency rules".
- **T198** `:418-438`, `## decision · purity means Montenegro's; [...] (operator ruling)`. Defines **purity**: "Settled: *purity* in this specification is Montenegro's [...]. The import rule is not purity and needs its own name." op: "it seems that Montegro's is more consistent with canonical hexagonal arch. [...]".
- **T199** `:694-725`, `## decision · purity is a design principle only; every other use of the word is a naming defect (operator ruling)`.
  - Ruling: "*purity* names Montenegro's design principle (point 2) and nothing else."
  - The Harness-Purity Invariant is "a misnomer"; *portability* is suggested but not ruled.
  - op: "[...] I think purity is a design principle and not a folder/physical separation [...]".
- **T200** `:727-742`, `## decision · encapsulation, as gzkit's Python builds it (operator ruling)`. Defines **encapsulation** as three requirements. op: "Yes, those three".
- **T201** `:798-808`, `## decision · the principles' scope: [...] (operator ruling)`. Defines **completeness** (C1, C2): "Group A's principles are now settled: purity (point 2), encapsulation (E1 to E3) and completeness (C1, C2)." op: "Yes, that split".
- **T202** `:783-791`, `## decision · values inside the hexagon, `GzkitError` outside; [...]`. Defines **inside the walls**: "*inside the walls* is the whole hexagon, the domain and the handlers". (borderline; agent-confirmed)
- **T203** `:830-842`, `## decision · the package list is named the *hexagonal architecture system package map* (operator ruling)`. "Settled as a term: **the hexagonal architecture system package map** [...] *_Avoid_: hexagon declaration, rule configuration*; the house-style run's *whole-system map* names the same thing." op: "ok, i get it "hexagaonal architecture system package map" - pyproject.toml?"
- **T204** `:849-859`, `## decision · canon rule 7 is overturned; the package design is ruled (operator ruling)`. "`src/gzkit/core/` is the hexagon, everything inside the walls". op: "Yes, rule it". (borderline; redefines *core*)
- **T205** `:245-248`, `## decision · the parts, the transformation sequence and the core's contents (operator ruling); [...]`. "**The parts are six:** primary (driving) adapters, input ports, input handlers or services, domain entities, output ports, secondary (driven) adapters." "**The domain layer, the core, holds** entities, value objects, aggregates and domain services."
- **T206** `:906-914`, `## decision · the domain's ubiquitous language is the drydock's ruled ladder, not today's names`. "it uses the ruled ladder (change proposal, engineering order, work package, task card, architecture decision record, block), and today's names (feature ADR, OBPI) are treated as the legacy terms". op: "don't forget, the drydock will produce new names to replace mADR, OBPI, etc." UNCERTAIN whether ruled. Conflicts with T176/T177 (see § 3).
- **T207** `:1011-1027`, `## decision · value objects are frozen Pydantic models, [...] (operator ruling)`. Defines **value object**. op: "yes, A". (borderline)
- **T208** `:1073-1075`, `## decision · entities are frozen; each change returns a new version (operator ruling)`. Defines **entity**. op: "yes, B". (borderline)
- **T209** `:1269-1276`, `## decision · a DTO is a frozen Pydantic model with types and no domain rules (operator ruling)`. Defines **DTO** and command/query. op: "agree with your yes to DTOs".
- **T210** `:1327-1335`, `## decision · the kernel ships the domain and message base classes, [...] (operator ruling)`. Names `ValueObject`, `Entity`, `DomainEvent`, `Command`, `Query` and `Dto`. (borderline: code identifiers)
- **T211** `:1680-1704`, `## decision · ports and handlers are identified by Protocol and name, not by marker decorators (operator ruling)`. Renames `XUseCase` → `XHandler`, and defines *marker* and *wrapper*. (borderline)
- **T212** `:1405-1422`, `## decision · every ledger event type belongs to an entity (operator ruling)`. Rejects *observation* as an unowned event kind: "each of the 78 receives an owning entity and a drydock name". (borderline)
- **T213** `:1383-1396`, `## decision · a domain event and a ledger event are one fact in two shapes (operator ruling)`. (borderline)
- **T214** `:1565-1584`, `## decision · the agent's published-language recommendation is withdrawn` and `## decision · outside readers get a small set of versioned integration events, [...] (operator ruling)`. Adopts **integration event**; withdraws *published language* for `gzkit.ledger.v1`. op: "Yes".
- **T215** `:1861-1880`, `:1914-1918`, `## decision · the Behave ruling is reversed: [...]`. Defines **BDD**: "*"the rules for using BDD in gzkit seem clear: if we are dealing with the contract of outward/consumer-facing, then Behave and BDD are warranted."* Recorded as the rule's canonical wording."
- **T216** `:2131-2146`, `## decision · term: a Table 8.3 row is a *variant* (operator ruling)`.
  - "Settled, held here as a term until the project glossary's home is named: a **variant** is one member of a hexagon handler's result union [...] _Avoid_: *scenario* (the Behave scenario), *outcome* or *outcome row* (the catalog Outcome), *path*, *case*."
  - op: "A: variant". Dated 2026-11-11.
- **T217** `:2046-2103`, `## decision · row 1 is redrafted on the requirements catalog and the four levels (operator correction)`.
  - Adopts requirements catalog, feature package, work package (the mADR's successor), work order (the OBPI's successor), task, Release Package, catalog outcome and classic ADR.
  - op: "the work package is the old mADR, the work order is the old OBPI." `[#1421: work order]`
- **T218** `:2542-2551`, `## decision · row 4, sixth item: gz-rnd's row 1 relabelled [...] (operator ruling)`. Relabels *ADR / OBPI* as *catalog, packages, orders and decision records*. op: "gz-rnd label". Dated 2026-11-12.
- **T219** `:2352-2373`, `## decision · the AirlineOps context practice is carried; its six names are not (operator ruling)`. "Not carried: the six names (`Discovery | Planning | Acquisition | Ingestion | Validation | Reporting`)". op: "A: carry practice".
- **T220** `:2383-2386`, `## decision · ownership does not split gzkit's contexts (operator ruling)`. "Personas are not teams." (borderline)
- **T221** `:2323-2344`, `## decision · the order things derive in: [...]; the ontology depicts (operator ruling)`. Subdomains are "classed core, supporting or generic"; "The ontology depicts the result. It does not define it." (borderline)
- **T222** `:2302-2310`, `## decision · two findings on the families, [...] (operator ruling)`. Cites the 2026-10-30 ruling on three-letter family codes (`AIR`, `SES`, `CTL`, ...). (borderline: ruled outside this record)
- The view `hexagonal-specification/review.md` restates these entries (`:48`, `:50-52`, `:68-69`, `:76-77`, `:82`, `:113-114`, `:135-136`, `:139-141`, `:152`, `:162`, `:165`, `:174`) and holds no authority.

### check-outcome-reporting.md (opened 2026-11-22)
- **T223** `:196-205`, `## decision · term: run-state, beside subject-state`.
  - "**Subject-state**: what a check found about what it guards (passed, failed). **Run-state**: what happened to the check itself (not run, demoted, not observed). _Avoid_: *skip* for the family, since a skip is one run-state; *inconclusive* for the family, since `tests.md` uses it for one member. Held here as a `decision` until the project glossary has a home [...]."
  - No operator words; the entry carries no "Ruled." marker and is covered only by the sign-off "1. fund; 2. approve" (`:392`). UNCERTAIN whether operator-ruled.
  - `review.md:53` marks the member names "sourced, provisional [...] The final names wait on the row-7 research."
- **T224** `:178-194`, `## decision · one class, one outcome contract`. Adopts **outcome contract**. op: "One class, one contract (Rec.)". (borderline)
- **T225** `:207-223`, `## decision · a run-state grounds at the check's own level`. "the report reads *demoted: not observed*, never ✓". op: "Grounds at its own level (Rec.)". (borderline)

### conceptual-model.md (opened 2026-11-25; **no sign-off**: the Close is empty, `:868-876`, and "no row of the disposition map carries the operator's go", `:880-881`)
- **T226** `:278-286`, `## decision · a discrepancy combines the in-service and the development-assurance senses`. Defines **discrepancy**. op: "do not be afraid to offer me options. it is a combination of both of these: [...]".
- **T227** `:288-299`, `## decision · a discrepancy is measured against declared intent of record`. Adopts **declared intent of record**: "a gzkit discrepancy is a finding that gzkit's behavior, process or life-cycle data does not meet its declared intent of record." op: "A: Declared intent of record".
- **T228** `:321-332`, `## decision · the GHI is the discrepancy's record`. Makes "the list of discrepancies a view over GHIs" and retires `DSC-` lines. op: "A: GHI is its record". `[#1421: list of discrepancies, redefined]`
- **T229** `:385-395`, `## decision · a GHI's axes fall in three groups, each axis with one name and one home`. Adopts the group names *what it is*, *where it stands* and *how it is ended*; "*class* naming one axis only". op: "A: Three groups, one home each".
- **T230** `:397-410`, `## decision · a discrepancy's class is behavior, process or life-cycle data`. Adopts class values behavior, process and life-cycle data: "*Enhancement* and *investigation* leave the class axis". op: "A: Behavior/process/data".
- **T231** `:412-420`, `## decision · the class lives in exactly one namespaced label`. Adopts `class:behavior`, `class:process` and `class:life-cycle-data`. op: "A: One namespaced label". (borderline)
- **T232** `:422-429`, `## decision · the lifecycle state is derived, never stored`. Defines *recorded*, *classified*, *resolved* and *closed* from facts. op: "A: Derived, not stored".
- **T233** `:431-442`, ``## decision · how a discrepancy surfaced is one of six, in one `found:*` label``. Adopts six `found:*` values; renames `eval-feedback` to `found:eval-feedback`. op: "A: Six values, one label".
- **T234** `:455-470`, `## decision · no fixed severity axis; MX reads the hold on return to service`. Adopts **urgency** and **the hold on return to service**; retires *severity* as a stored axis. op: "yes, record that and move to readiness".
- **T235** `:472-480`, `## decision · readiness stays triage's per-run reading, settled by canon`. Applies T12. (borderline)
- **T236** `:482-494`, `## decision · a GHI carries no stored route`. "So route leaves the GHI's classification." op: "C: No stored route".
- **T237** `:519-551`, `## decision · per-issue native features first; class and found stay labels`. Maps the dispositions *fixed*, *duplicate*, *superseded*, *withdrawn* and *won't-fix* to native close reasons. op: "yes, A — record it and move on". (borderline)
- **T238** `:575-590`, `## decision · the secondary labels retire; sensitivity is read from the diff`. Retires the labels `runtime`, `security` and `tech-debt`. op: "A: Retire all three". (borderline)
- **T239** `:676-690`, `## decision · a discrepancy is one failure mechanism; family groups discrepancies`.
  - Adopts **failure mechanism** and **family**: "*class of failure* retired as a name, freeing *class* for the ruled axis [...] Recommended A. Operator: *"Two concepts (Recommended)"*."
  - Dated 2026-11-25 (inf.). Unlicensed: no sign-off. `[#1421: class of failure]`
- **T240** `:695-707`, `## decision · family is a reading, never stored on the GHI`. op: "Not stored (Recommended)".
- **T241** `:709-724`, `## decision · a failure mechanism is drawn per source change, its reach every consumer`. Defines **failure mechanism** and **reach**. op: "Per source change (Recommended)".
- **T242** `:744-754`, ``## decision · `last_reviewed` records a review, never an edit``. op: "Review-only date (Recommended)". (borderline: a field's meaning)
- **T243** `:795-836`, `## decision · RP-12's kit obligations are construction, built legitimately in the drydock`.
  - Defines **construction** and **FIX**: "a FIX answers a failure of built work to meet an obligation already of record".
  - Defines **drydock**: "A drydock repairs, refits, rearms and upgrades".
  - op: "A, but we don't need to wait for civil rule - classic dry dock is for repair, refit, rearm, or even upgrade [...]". Dated 2026-11-27.
- **T244** `:838-852`, `## decision · W9 stands, and a paused ruling is checked, never put again`. "a FIX is atomic". Dated 2026-11-27. (borderline)
- Usage, not a ruling here: `:776-784` records the operator's words (2026-11-27): "a work order (the new obpi) needs to check to see the state of the release package". This was booked as RP-4 ruling 9 in `docs/governance/harbor-ro4-release.md` (not read). `[#1421: work order]`

### inspection-method.md (opened 2026-11-30)
- **T245** `:89-101`, `## decision · a control's red witness is one red-green pair, recorded with receipts`. Defines **red witness** as a **red-green pair**. op: "A: One red-green pair (Rec.)".
- **T246** `:75-87`, `## decision · the core model: three levels, [...]`. **dock trial** moves to once per drydock: "RP-12 ruling 27's per-order dock trial becomes one per drydock". op: "I like "A," but why is this confused at all? [...]".
- **T247** `:111-123`, `## decision · the crew runs the drydock's dock trial; the QAI inspects each pair`. Makes **the crew** the runner, amending "run by the restorer". op: "A: The crew (Rec.)".
- **T248** `:195`, in `## decision · every order of RP-12, O1 to O9, [...]`. Withdraws **build order** for **repair order**: "**Correction, at the operator's word.** The question rested on a category the agent coined: *"build orders"* [...] RP-12 ruling 25 rules them **repair orders**". op: "are vibing ad hoc terminology here? ==> "build orders O1 to O9."" (not in #1421)
- **T249** `:225`, "**Terms.**" in `## decision · one rule for prior work: [...]`. "They used *tranche* and *bare acts*, which the strata ruling retired (*tranche* to repair order, *act* to task); the operator, verbatim: *"build order, tranche, etc. we need to stop using these informal terms."*" `[#1421: tranche, act]`
- **T250** `:249-254`, `:262-266`, `:275`, `:277`, `:280`, in `## decision · the review, walked with the operator in session` and the Disposition map.
  - Inventories retired and untaken terms: "*work order*, retired 2026-10-16 and used again as a level term from 2026-11-03, `safe-mode-doctrine.md` lines 43, 52 and 90 disagreeing; *class of failure*, [...] *availability*, not taken".
  - Records the agent's informalisms *the kit* and *page orders*.
  - Redefines **accepted** as accepted "at RP-12's return to service" (`:264`).
  - Row 2 files GHI #1421. Row 7 opens "the glossary's home" run.
  - op: "all three". Dated 2026-11-30.
- Also from this record, not separately counted: `:207-213` quotes the strata ruling (T160); `:179-183` uses **blocking line** on the list of discrepancies (canon applied); `:237-243` holds that model-oriented surfaces are **controls** (canon applied); `:251` covers four units: control, repair order, repair package, drydock (op: "yes").

---

## 2. Glossary deferrals and holds ("held until the glossary has a home", "lands in the glossary")

- `design-amendment.md:511`, `:513-515`, `:528-531`, `:691`. "*amendment*" is held: "The "amendment" term lands in the glossary once that run names the glossary's home."
- `ghi-batch-closure.md:304`, `:306-309`, `:384-385`. readiness, landing queue and ruling docket are held. `:306-309`: "The skill routes terms to `GLOSSARY.md` at the repo root, and that file does not exist. [...] ruled (its Q8 [...]) that terms wait for the DDD run to name the home."
- `renewing-vows.md:2091`, `:2095`, `:2295`, `:3102-3103`, `:3132`, `:3278-3279`, `:3450-3451`, `:4345-4358`, `:4380-4381`, `:4407-4408`, `:4433-4434`, `:4439-4440`, `:4459-4460`, `:5041`. These hold the nomenclature table, maintenance record entry, position/role/crew, commander/captain/crew, the five force terms and the candidate glossary's Avoid list. `:5128` mentions a glossary ambiguously; it probably means the external DAU Glossary (UNCERTAIN).
- `renewing-vows/doctrine-merge.md:72`: "the glossary is held here until the DDD run names its home." `:364`: "> Held here until the glossary's home is named (the DDD-discipline run decides it)." `:744` (open question 7): "**Whether the military names enter the doctrine's text** or a glossary beside it." This is unanswered.
- `renewing-vows/where-things-stand-2026-10-11.md:136-137`: "The glossary has no home. It is held in `doctrine-merge.md` Part 0 until a DDD-discipline R&D run names one, and `docs/rnd/` holds no such run."
- `contractor-kit.md:306-307` (repairer, inspector and restorer held), `:597` ("Terms held by this rule until the glossary has a home:"), and `:1052-1053` (the crosswalk's "home is the glossary's, unsettled until the DDD-discipline run names it; held in this record until then").
- `hexagonal-specification.md:2141`: *variant* is held. It later landed in `.gzkit/rules/tests.md` 0.28.0 (`:2502-2504`).
- `check-outcome-reporting.md:204-205`: run-state and subject-state are held. `review.md:53`: "The final names wait on the row-7 research."
- `inspection-method.md:254`, `:260`, `:280`, and `inspection-method/review.md:72`: these commission "the glossary's home" run.
- `conceptual-model.md:39-63` quotes Q8, rnd-discipline and PRD § 2.1. `:180-184` records the operator saying the DDD run was left unstarted: "leaving that rnd unstarted is not good".
- No glossary deferral appears in: house-style (its names are deferred to "diamond 2", `:1228-1230`), repair-work-organization, four-records ("Left open for R&D: the names", `:96`; "The four records' stand-in names are not ruled names", `:353`), subagent-folding, ghi-landscape, big-picture-skill, or any source extract.

---

## 3. Terms ruled one way and later ruled differently (contradictions and supersessions), quoting both

1. **work order.**
   - (a) As the GHI: `design-amendment.md:403-404` (2026-09-27), "*work order*, which canon reserves for a GHI". The same sense appears in `ghi-batch-closure/sources/readiness-2026-09-27.json:181`, quoting GHI #810: "the GHI is the work order and the receipt".
   - (b) Retired: `renewing-vows/doctrine-merge.md:141-142`, "the term "work order" was retired on 2026-10-16 (verbatim: 'retire it, work package everywhere')".
   - (c) Restored: `repair-work-organization.md:187`, "The word *work order* returns at this level, reversing its retirement of 2026-10-16 on the operator's structure". `:465` (2026-11-03): "Under the correction the work order is the OBPI's successor".
   - The doctrine-merge amendment at `:127` then uses "each work or repair order's work" while `:141-142` still states the retirement.
   - (c) is an explicit reversal in the R&D records. `inspection-method.md:254` records that `safe-mode-doctrine.md` lines 43, 52 and 90 still disagree; that file is outside docs/rnd and was not read here. `[#1421]`
2. **The OBPI's and mADR's successors (the ladder).**
   - `renewing-vows.md:2068-2070` (2026-10-05): "work package (`WP-0.35.0-10-<slug>`) for the OBPI; [...] engineering order (`EO-0.35.0-<slug>`) for the feature bundle the "(m)ADR" was standing in for".
   - `four-records.md:242` (2026-10-30): "The feature pack is the mADR's successor, as the work pack is the OBPI's."
   - Against both, `repair-work-organization.md:510` (2026-11-03): "the feature package is the **epic**, and the work package, the mADR's successor, is the **story**". Also `:465`: "the work order is the OBPI's successor".
   - Recorded in place only at `four-records.md:246` ("*Amended 2026-11-03*"). Left unamended: `four-records.md:222`, `:326` and `:335`; `four-records/review.md:26`; `renewing-vows/identifier-migration-program.md:13-20`; `doctrine-merge.md:435`; and `hexagonal-specification.md:911` (2026-11-08), which still treats the 2026-10-05 ladder as the domain's ubiquitous language although `:2066`/`:2078` in the same record state the 2026-11-03 mapping.
3. **task card → task.**
   - `renewing-vows.md:2070`: "task card (keep `TASK-`)". `vocabulary-matrix.md:52`, B5: "**task card**" | "ruled (2026-10-05)".
   - Against: `repair-work-organization.md:410-417`, "the unit of action is the **task**. *Task card* is dropped".
4. **"A repair order is a work package"** (RO-5 ruling 1, relayed at `vocabulary-matrix.md:49`) against `repair-work-organization.md:132`: "This corrects the sentence in RO-5 ruling 1, *"A repair order is a work package"*: the record that ruling built is the repair package."
5. **hangar / drydock.**
   - `contractor-kit.md:2746-2748` (2026-10-27): "*Hangar* is the standing-maintenance level [...] *Drydock* is the drastic level".
   - Against: `repair-work-organization.md:231-233`, "*Hangar* and *drydock* are synonyms for the out-of-service place. [...] This reverses *one condition with a standby level commanded at entry: hangar or drydock* (2026-10-27) on its two values." Explicit reversal.
6. **dock trial: per job order or per drydock; who runs it.**
   - `contractor-kit.md:649`: "Taken: the dock trial per job order" (option text "run by the restorer").
   - Against: `inspection-method.md:79`, "RP-12 ruling 27's per-order dock trial becomes one per drydock", and `:119-121`, which moves the trial to "the crew". Explicit amendment.
   - `vocabulary-matrix.md:72` (C8) still reads "Run, ruled: one per job order."
7. **return to service.**
   - `doctrine-merge.md:123-124` (Part 0): "in gzkit, Gate 5 attestation, which is return to service". The same sense is in `vocabulary-matrix.md:36` (A2).
   - Against: `repair-work-organization.md:556-557`, "Return to service is the operator's act at the return to service package's close [...] Part 0's *Release* term amended so Gate 5 is not itself the return to service."
   - Amended in place at `doctrine-merge.md:125-129`. The glossary row at `doctrine-merge.md:387` ("attestation (Gate 5) | return to service") was not amended.
8. **job order.** `contractor-kit.md:425-436` adopts it. `:1325-1326` supersedes it: "*job order*, held since question 10, is superseded as gzkit's name". Explicit.
9. **punch list.**
   - `contractor-kit.md:823-829` rules the punch list as one of three records.
   - `:1551-1558` renames it list of discrepancies. Explicit.
   - Separately, `ghi-batch-closure.md:316-317` (2026-09-27) rejects *punch list* as a synonym for **ruling docket**. Both records avoid *punch list*, but they map it to different concepts. `[#1421]`
10. **lockout.**
    - `contractor-kit.md:1091`: "lockout → tag-out; lockout log → tag-out log". `contractor-kit/review.md:132` lists *lockout* as "Contradicted and retired".
    - Against: `contractor-kit.md:1911-1912` (after the rename), where the mode signals are "**safe mode, standby, lockout**". `vocabulary-matrix.md:41` (A7) agrees: "safe mode, standby and lockout".
    - The record does not say whether this *lockout* is the retired word or a separate term. UNCERTAIN.
11. **register.**
    - `contractor-kit.md:2924`: "**register** is retired inside the hangar for this record."
    - Later entries still say "the contract's register" (`:3121-3125`, `:3200-3202`). Unresolved in the file.
12. **epic.**
    - `four-records.md:78-79` (2026-10-30): "SAFe-style Feature/Epic is judged to carry agile's baggage."
    - Against: `repair-work-organization.md:510` (2026-11-03), "the feature package is the **epic**". Neither record notes the reversal.
13. **concept of operations / placement.**
    - `renewing-vows.md:1958`: "**Ruled 2026-10-07: under the constitution, above the PRD.**"
    - Against: `:2691-2693`, "**The placement ruling of 2026-10-07 is superseded** as far as it made the concept of operations a document of its own." Explicit. The Close frontier item 1 (`:5077-5078`) was not updated.
14. **general orders → standing orders.**
    - `renewing-vows.md:2015-2023` adopts "general orders".
    - The ruled statement (`:4102-4103`; `doctrine-merge.md:86-87`, `:428`) says "standing orders". No rename is recorded. UNCERTAIN whether this is drift or a supersession.
15. **crew ownership.**
    - `renewing-vows.md:2936`: ""crew" is this record's word, not the operator's".
    - Against: `:3112-3114`, ""Crew" is the operator's word for the actor. The earlier remarks [...] are superseded." Explicit.
16. **Article 3 title.**
    - Ratified as "The model is a crew resource, not a crew member" (`renewing-vows.md:1420`).
    - Re-ruled at `:3145` and retitled at `:4455-4456`: "The model is crew, never in command".
    - `doctrine-merge.md:490` and `:760` (Appendix A) still carry the old title.
17. **constitution.**
    - `renewing-vows.md:2434-2437`: a small constitution in Draft.
    - Against: `:4397-4400`, "the small-constitution draft of 2026-10-07 is withdrawn in full." Explicit.
18. **sea trial.**
    - Part 0 (quoted `contractor-kit.md:885-886`): "Sea trial. One work package run on a fresh install of the released wheel." The doctrine says it is "not a condition of leaving the drydock" (`:639-640`).
    - Against: `:665-679`, the sea trial gates exit in two forms ("Best" or "Better"). The record says "Question 16 amends ratified text in three places" (`:885`).
19. **core.**
    - `hexagonal-specification.md:248`: "**The domain layer, the core, holds** entities, value objects, aggregates and domain services."
    - Against: `:851-852`, "`src/gzkit/core/` is the hexagon, everything inside the walls". `:2333-2334` uses Khononov's *core* subdomain, a third sense. Not reconciled.
20. **route.**
    - `ghi-batch-closure.md:312-313`: "_Avoid_: *route* (which `ghi-triage` already uses for authority)."
    - `conceptual-model.md:433`, `:441`: "the surfacing route", placed in *what it is*. `:493`: "So route leaves the GHI's classification." Two senses of one name; not reconciled.
21. **severity / family / lifecycle inside conceptual-model.** All are explicit amendments within the run.
    - severity: placed in *what it is* (`:389-390`), then removed at `:468`, "So *severity* leaves the *what it is* group."
    - family: in *what it is* at `:390`, then `:706-707`, "Family leaves it as a stored axis".
22. **class of failure.**
    - Retired at `conceptual-model.md:681`: "*class of failure* retired as a name".
    - The same record quotes canon still using it: `AGENTS.md` "1. Fix the class of failure, not the instance." (`:622`), and `ghi-author`'s "## Class of failure" (`:626`).
    - Unlicensed: no sign-off. `[#1421]`
23. **Four-record names: stand-in or ruled.**
    - `four-records.md:306`: "the only new name is *feature package*". `four-records/review.md:52-56` marks each name "**ruled**".
    - Against: `four-records.md:353`, "The four records' stand-in names are not ruled names." An internal contradiction; `:353` was not updated after T27.
24. **returns → produces.** `subagent-folding.md:391-393` (Q6, "isolates / returns") is superseded at `:432-434`: "The ruled name `returns` is not coined: the source's own term `produces` is kept." Explicit.
25. **outcome row → variant.** `hexagonal-specification.md:1891` uses "outcome rows". Superseded at `:2145-2146`: "Earlier entries in this record that say *outcome row* mean a variant and stand as written." Explicit.
26. **whole-system map → package map.** `house-style.md:498-509` ("*boundary* meaning this whole-system map") against `hexagonal-specification.md:1636`: "whose map this run renamed the hexagonal architecture system package map".
27. **out-of-service package → return to service package.** `repair-work-organization.md:197` holds it provisionally. `:259`: "*Out-of-service package* is withdrawn." Explicit.
28. **Glossary home.**
    - 2026-09-17: "`GLOSSARY.md` at repo root" (quoted `design-amendment.md:427-431`).
    - Against: `:434-436`, "The premise was false: PRD § 2.1 existed. [...] Canon now declares two glossary homes". Q8 returns the home to the DDD run without formally retiring the 2026-09-17 ruling.
    - Separately, `contractor-kit.md:862-863`/`:877` cite a "ratified glossary, `docs/rnd/renewing-vows/doctrine-merge.md` Part 0 § Terms". `doctrine-merge.md:72` says Part 0's Terms were ratified but "the glossary is held here" (the "The names" table). Two things are called "the glossary" in Part 0.

---

## 4. GHI #1421's terms (`gh issue view 1421 --comments`, read 2026-12-05)

From the body, under Expected:
- *tranche* → **repair order**, and *act* → **task**. Source cited: the strata ruling, `docs/rnd/repair-work-organization.md`, "Package at RO level (Recommended)", 2026-11-02. In this inventory: T160 and T249.
- *punch list* → **list of discrepancies**. Source cited: matrix row B8, 2026-10-25, `docs/rnd/contractor-kit.md`. In this inventory: T128, T151 and vocabulary-matrix B8.
- *repairer* and *restorer*, retired as role names. In this inventory: T125.
- *closeout review*, not taken. In this inventory: T145.
- *availability*, not taken. In this inventory: T148 and T162.
- *work order*: "one standing answer in the doctrine, retired or a live level term, not both". In this inventory: T69, T161, T176, T217, and § 3 item 1.
- *class of failure*: listed under uncertainties as ruled retired in `docs/rnd/conceptual-model.md` (operator: "Two concepts (Recommended)") but unlicensed, since that run has no sign-off. In this inventory: T239.

From the comments (operator, 2026-11-30):
- *ruling* is an operator-flagged candidate: "even this "ruling," which shows up all over my projects (and seems to be an LLM-ism) is yet another informalism [...]". Then: "even with "ruling," it needs glossary-level definition so use is defined and consistent". No record in docs/rnd defines *ruling*. `conceptual-model.md:122-125` records "ruling *n*" as an undesigned sub-unit, and `:155` lists "a ruling and the requirement [...] it carries" as an unruled conflation.

Terms the R&D records retire, reject or decline that #1421 does **not** list:
- From inspection-method: *build order* (T248); *the kit* and *page orders* (agent informalisms, T250, with no replacement ruled).
- From contractor-kit: *orchestrator*, *integrator*, *Contracting Officer*, *Commanding Officer* and *operational commander* (for the human), *job order* (as gzkit's name), *lockout*/*lockout log*, *compliance register*, *register* (inside the hangar), *fix cycle*, *position relief briefing*, *restoration activity*, factory floor and assembly mode as signal values, *revision* as a change rung, and *task card*.
- From renewing-vows: *watch*, *duty officer*, *hazard log*, *objectives* (for gates), *pilot*/*assessor*/*briefer* (for agents), *prioritised target list*, *maintenance planning document* (as the registry's name), *logbook*, *weekly*/*each week*, *the account*, *apex* unqualified, *sidecar*, *assurance level*, *consequence band*, *severity* (for the scale), *sortie-model*, `light` (effort), and `--fast`.
- From repair-work-organization: *out-of-service package*, *return to service plan*, and the level labels Why/Grouping.
- From other records:
  - ghi-batch-closure: *route*, *batch* and *backlog* (and *punch list*, with a different mapping).
  - hexagonal-specification: *composition root*, *bootstrap*, *assembly*, *core purity*, *import purity*, *hexagon declaration*, *rule configuration*, *scenario*/*outcome row*/*path*/*case* (for variant), and *published language* (for the ledger).
  - conceptual-model: *severity* (as an axis), the labels `runtime`/`security`/`tech-debt`, and `DSC-` lines.
  - subagent-folding: `returns`.
  - four-records: SAFe Feature/Epic (later reversed, § 3 item 12) and the BOM/WBS vocabulary.
  - design-amendment: *revision*, *engineering change notice*, *erratum*, *correction*, *patch* and *supersession* (as the act); and *acknowledgement* (for Gate 5).

---

## 5. Not counted: source-file annotations and usages

- **External extracts with no gzkit term decision:**
  - all 16 + 5 contractor-kit regulatory extracts;
  - the four contractor-kit inventories and four verify-inventory audits (their `[reading]` lines map source wording to R&D role phrases but settle nothing, e.g. `inventory-aviation-civil.md:60`, `:83`, `:120`; `inventory-navy-jfmm-v5.md:506`; `inventory-maritime.md:182`);
  - `meyer-design-by-contract.md`;
  - the 22 `renewing-vows/sources/us-gov-*.md`, 14 `std-*`, 4 `src-*`, 2 READMEs and `eu-easa-amp-compliance-checklist.md`;
  - the 10 four-records sources;
  - `faa-8900-1-vol20-extract.md`, `letter-checks.md` and `pyproject-tool-table-2026-11-08.md`;
  - the three big-picture-skill sources;
  - `cosmic-python-reading-2026-11-08.md` ("This report decides nothing", `:14`) and `uv-boundary-enforcement-2026-11-09.md`.
- **Agent sourcing verdicts in renewing-vows us-gov sources** (these inform, they do not rule):
  - "open problem report" preferred over "deferred defect (MEL item)" (`us-gov-faa-ac-00-71-open-problem-reports.md:75`);
  - "scheduled work package" for a packaged visit (`us-gov-faa-ac-120-16g-maintenance-programs.md:112`);
  - "assessor"/"briefer" NOT VERIFIED (`us-gov-faa-ac-120-71b-sop-pm.md:150`);
  - "Watch" NOT VERIFIED (`us-gov-faa-jo-7210-3-para-2-2-4.md:112`);
  - "hazard log" NOT VERIFIED (`us-gov-14cfr-part5-sms.md:149`);
  - "letter check" NOT VERIFIED (`us-gov-14cfr-121-subpart-L.md:116`).
  - The IOC/FOC application is cited at `us-gov-dau-glossary-ioc-foc.md:34` ("ruled 2026-10-07"); it is ruled at T43.
- **Proposed-only names:**
  - `ship-repair.md:123`: "the repair-contractor / restoration-contractor split under study". Never ruled.
  - `renewing-vows.md:2638-2654`: "operation planning". Not ruled.
  - `doctrine-merge.md` rows marked "sourced" or "term" with no ruling (`:379-434`; e.g. lodestar → doctrine library, ledger → configuration status accounting, GHI → problem report, handoff → position relief briefing, V.I.B.E.S. → normalisation of deviance).
  - `maintenance-visit-advice.md:67-71`: visit names.
  - house-style register and map key names, left to diamond 2.
  - hexagonal *portability*, *kernel*, and the inner package names.
  - check-outcome R/P "shapes".
  - census role labels (gate, safeguard, tripwire, alarm, monitor).
  - `prompt-audit-2026-11-25-proposed.diff` renames ("Nothing in this file has been applied", `:1`).
- **Live uses of #1421 terms inside R&D records (no ruling, usage only):**
  - tranche: `check-outcome-reporting.md:252-253`, `:267`, `:365`; `hexagonal-specification.md:1987`, `:2306`, `:2565`, `:2577`; `house-style.md` (about 11 lines, mostly quoting RP section names); `contractor-kit.md:98`, `:428`, `:458`, `:1295`, `:3188-3192`, `:3277`; `contractor-kit/review.md:146`, `:160`; `renewing-vows.md:4950`, `:4979`; `where-things-stand-2026-10-11.md:75-76`.
  - act: `doctrine-merge.md:140` ("act-by-act record"); `census-model-surfaces.md:375`, `:531` (banner "every act is one commit"); `pipeline-regressions-2026-10-25.md:25`, `:44`, `:71`; `prompt-audit-2026-11-25-proposed.diff:106-108` (keeps "which each act sweeps").
  - availability: `inspection-method.md:51`, `:63`; `inspection-method/review.md:13`, `:36` (JFMM's sense).
  - restorer: `inspection-method.md:121`; `contractor-kit.md:1710-1711`.
  - punch list: `census-model-surfaces.md:375`, `:529` (quoted banner); `pipeline-regressions-2026-10-25.md:13`, `:44`, `:201`.
  - class of failure: `check-outcome-reporting.md:137`; `population-read-2026-11-22.md` (about 15 "Class of failure (verbatim):" labels quoting GHI bodies); `defect-review.md:51`.
  - work order: `renewing-vows.md:4497`, `:4923`; `defect-review.md:60`; `inventory-maritime.md:152`; `house-style.md:449`, `:469`; `design-amendment.md:689`.

## 6. Uncertainties, collected

- Whether these entries are operator-ruled is uncertain: T11, T41, T206 and T223 (no operator words, or the operator words cover a sibling question); T156–T158 (matrix rows marked "ruled" whose record entry was not located); T168, T170 and T181 (the agent's reading or wording); T39 (the 2026-10-05 nomenclature table beyond its explicitly ruled rows).
- The conceptual-model run has no sign-off, so T226–T244 are recorded rulings of an unsigned run.
- Most dates are inferred; each entry says which.
- Outside docs/rnd and not read here: `.gzkit/handoffs/rulings.jsonl`, `docs/governance/safe-mode-doctrine.md`, `docs/governance/GovZero/command-doctrine.md`, `docs/governance/harbor-ro4-release.md` and the RP-12 page. Several entries cite these as where a ruling was booked.
- Line numbers and quotes outside the 36 re-checked lines are as the reading tracks reported them.
