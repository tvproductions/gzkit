<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# The Repair Order

**Status: DRAFT for the operator's review, 2027-01-01. It changes nothing until approved.** It gathers rulings already made and coins none. Where they conflict or stop short, § 9 says so and leaves the answer to the operator. Until approval, [the requirements model § 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home) stays the home of these terms.

**Sources.** *K30* is ruling 30 of [RP-0012](RP-0012-contractor-kit.md#rulings). *RM* is the requirements model. *R&D* is the signed-off [contractor-kit record](../rnd/contractor-kit.md), which RP-0012 says governs wherever the two disagree. *Page* is the drydock page, `AGENTS.override.md`. **Built** is what `gz` does today, read from the code on 2027-01-01.

## 1. What it is

A Repair Order, `RO-nnnn-<slug>`, is one piece of repair: the requirements that must hold again, and the tasks that make them hold. It sits in one Repair Package, `RP-`, which holds the scope and the reason. Gate 5 sits at the order (RM § 12, K2, K30).

| Level | Holds | Closes by |
|---|---|---|
| Repair Package | why, scope, the files it may change, its orders | the operator's separate act, once every order is closed (K76) |
| **Repair Order** | **its requirements, their proof, its inspection** | **Gate 5, on the operator's words** |
| Task | one recorded action | one commit with its `Task:` trailer |

In normal service an independent reviewer's confirmation closes a Repair Order, and Gate 5 is not used (W79, RM § 13.1).

## 2. What it must say before work starts

The operator ruled the contents on 2026-10-25 (*"A"*): the order's specification is a **job order**, *"goal, scope (what may be disconnected), trials that show the work done, structural stops"*, changed only by the operator's change order (R&D, `contractor-kit.md` line 425).

| Part | What the ruling says of it | Built |
|---|---|---|
| **Goal** | the word alone | `purpose`, *"What the order delivers or restores"* |
| **Scope** | *"what may be disconnected"*; *"work wholly outside scope is a new job order"* | **No field.** The package's list of files is the nearest thing |
| **Trials** | *"trials that show the work done"* | **No field** |
| **Structural stops** | the words alone; not defined | **No field** |
| Starting plan | *"the repairer may reorder or rework within scope, recording each revision"* | `procedure` |
| Requirements | what the order binds: at least one (K61), each in one live order at a time (K53), listed in its record (RM § 13.1) | On the freeze event, not in the record |

Its remaining fields are its id, its package and its short names (K46, K49).

## 3. Its states

`opened → frozen → commenced → accepted → closed`, one step at a time (K44).

| Move | Who | What it needs |
|---|---|---|
| Open | operator | the operator's words (K52) |
| Freeze | see § 9, item 9 | the requirements, a risk note and an independent review of them (K46, K61). This seals the package's file list (K56) |
| Commence | coordinator (K144) | every tag hung and inspected, or a stated reason for none (K108, K117, K243) |
| Accept | see § 9, item 9 | every requirement proved and reviewed, every changed file on the list, every tag cleared or carried (K60, K88, K142, K171) |
| Close | operator | the final inspection signed (K271, K273), then Gate 5 |

Work may start only once it is commenced (K57, K116). An accepted, blocked or stopped order holds all production code until it is closed or released (K58).

## 4. Who does what

- **Operator:** initiates the package, opens the order (K52), issues change orders, may lift any stop (K222) and decides Gate 5.
- **Coordinator:** the session the operator talks to. It performs no work (RP-0012 § Carried from the record).
- **Craftsman:** repairs and restores. *"The performer of the repair never performs the restoration"* (R&D).
- **Inspector:** always a separate agent from the performer (R&D). It is dispatched by the runtime, and its findings reach the operator unedited (K236).

## 5. When work stops

A stop holds the order until the one named to answer it does, or the operator lifts it (K11 to K13, K222). The triggers are an unclear procedure; rework; a tag discrepancy; a surveillance hold; a result outside its specification; a destructive command; a change of scope; an inspector's finding; and a decision the operator owes (K206). A tag discrepancy or surveillance hold also holds the surface, and a change of scope the whole package (K11).

## 6. Review and inspection

- **Before the freeze:** one independent review of the requirements (Page; RM § 11).
- **At the end:** one independent review of the whole order (Page). It approves every requirement's proof in one receipt (operator, 2026-12-23).
- **Or the operator ends it.** Once one independent review has covered every requirement, whatever its verdict, the operator's ruling closes the review: it accepts what the review found (`wp-acceptance` manpage; operator, 2026-12-28).
- **Limit:** three rounds. Then a fresh agent sizes up what is left, once, and the operator rules: accept, waive, redesign or stop (Page).
- **Blocking:** a finding blocks only if it can happen in normal use, or can damage the ledger or Gate 5. Every other one goes to the operator as a list (Page).
- **Final inspection:** that the record is complete, every tag cleared and every surface restored (K14).

## 7. Gate 5

| Decision | Meaning | Carries |
|---|---|---|
| Proceed | delivered; its requirements hold | the risk that remains |
| Redirect | a new order in the same package replaces it | the order that replaces it |
| Pause | put off | the condition for coming back |
| Terminate | withdrawn, never delivered | nothing; its requirements return unbound |

(K30, K73.) Once an order proceeds, new work on a requirement it delivered is a new requirement that supersedes it (K83).

## 8. When it is done

No single ruling says. Read together they give this: a Repair Order is done when **its trials show the work done**, its requirements are proved and reviewed, its final inspection is signed, and the operator closes it at Gate 5. `gz` checks all of these but the first, because the order has nowhere to state its trials.

## 9. What does not fit, for the operator to rule

1. **The job order was never built.** Goal, scope, trials and stops were ruled on 2026-10-25. K46 (2026-11-05) made the record thin without mentioning them, and RP-0012 and the requirements model never name the job order.
2. **Nothing asks where the repair must work.** No ruling names systems or versions. Trials could carry it, but no ruling says so.
3. **What remains of trials.** The R&D has each job order state its dock trial. K201 (2026-11-22) withdrew the full-strength trial of each order and deferred its checks to the sea trial. It does not say whether the order must still state what shows its own work done.
4. **Inspection comes after acceptance.** The R&D (C10) has the inspector's final inspection, then the operator's acceptance, *"Gate 5"*, then closed. Built, the order is accepted, then inspected, then closed (K271 and the `wp-order-accept` manpage). K69 refuses a block on an accepted order because *"Final inspection is done"*; as built, it is not.
5. **A fault found after acceptance cannot be repaired in the order.** No move leads back (K44), production code is held (K58), and the order takes no stop or rework (K69, K263). K263 has an inspector's finding recorded and cleared by the operator. The ways on are a new order, or closing with the fault known.
6. **Who opens an order.** K52 wants the operator's words for each. The contract says the agent *"may cut and run repair orders without a separate initiation for each"*.
7. **What the order binds.** RM § 13.1 has it bind fixes, `FIX-`, kept in `data/catalog/fixes.json` and listed in the order's record. Built, it binds repair requirements, `REQ-`, and lists none. This is already on the contract's list, steps 4 and 5.
8. **Where this page lives.** RM § 13 calls itself the one home and any second definition a defect. On approval, either this page becomes part of § 13, or § 13 points here for the Repair Order.
9. **Who freezes and who accepts.** RM § 12 gives the order level to *"Coordinator, inspector, operator"* without dividing the moves. Only opening, commencing and closing are ruled by name.
