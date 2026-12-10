# gz mx rts bind

Bind the open MX session to its return to service package, once. The operator's act.

## Usage

<!-- gz-validate-skip: command-shape -->
```bash
gz mx rts bind RTS --attestor ATTESTOR --operator-text TEXT [--json]
```

## Arguments

| Argument | Description |
|----------|-------------|
| `RTS` | The return to service package, its id or its short form, `RTS-0001` |
| `--attestor ATTESTOR` | Operator identity binding the session (required; never an agent) |
| `--operator-text TEXT` | The operator's words, verbatim (required) |
| `--json` | Print the session, the RTS and the booked `ts` as JSON |

## Runtime Behavior

- For the session opened before `gz mx enter` required a return to service package:
  books one `mx_session_bound` event naming the open session, the package, the attestor
  and the operator's words (contract § Rulings of 2026-12-10, act 4 decision 4). Every
  reader then resolves the session's package from its opening, else from this binding
  (`gzkit.mx.rts`).
- The operator's act: a call stamped as a subagent's exits 3, and a blank attestor or
  blank words exit 1 (RP-12 rulings 17, 32 and 225).
- Refuses, exit 3, booking nothing: a session whose opening cites a package or that is
  bound already, a package that backs another opening (W32, one per opening of the flag),
  and a closed package.
- No open session, or a package the store does not hold, exits 1.

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Binding booked |
| 1 | Blank attestor or words, no open session, or an unknown RTS |
| 2 | Usage error |
| 3 | Policy breach: a subagent's call, or a rule above refuses the binding |

## Examples

<!-- gz-validate-skip: command-shape -->
```bash
gz mx rts bind RTS-0001 --attestor g0 --operator-text "bind it"
```

Observed in a scratch project whose safe-mode session was opened before the requirement:

```console
$ uv run gz mx rts bind RTS-0001 --attestor g0 --operator-text "bind it"
Bound session ec74d67e-a69f-4002-86df-5a9102d5bc83 to RTS-0001-harbor-pilotage.
$ uv run gz mx rts bind RTS-0001 --attestor g0 --operator-text "bind it"
Session ec74d67e-a69f-4002-86df-5a9102d5bc83 already serves
RTS-0001-harbor-pilotage; a session is bound once, and only when its opening
cites no return to service package. The rulings are the contract's § Rulings of
2026-12-10, act 4. Nothing was written; correct the call and re-run `uv run gz
mx rts bind <RTS-id> --attestor g0 --operator-text <words>`.
```

## Related

- [`gz mx rts new`](mx-rts-new.md) — write a return to service package
- [`gz mx`](mx.md) — MX mode command group overview
