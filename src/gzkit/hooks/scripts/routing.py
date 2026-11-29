"""Routing-related Claude hook script generators."""

from textwrap import dedent


def _pipeline_router_script() -> str:
    """Return the pipeline router hook script."""
    return dedent(
        """\
            #!/usr/bin/env python3
            \"\"\"Pipeline Router Hook.

            PostToolUse hook on ExitPlanMode that routes the agent to
            `uv run gz obpi pipeline` after plan approval for OBPI work.

            How it works:
              1. Reads `.claude/plans/.plan-audit-receipt.json`
              2. If the receipt exists, names an OBPI, and has verdict `PASS`,
                 emit a routing instruction on stdout directing the agent to
                 invoke the canonical runtime command
              3. If the receipt is absent, invalid, or not `PASS`, exit silently

            Exit codes:
              0 - Always (PostToolUse hooks should not block)
            \"\"\"

            import json
            import os
            import sys
            from pathlib import Path


            def find_project_root(start: Path) -> Path:
                \"\"\"Find the project root by looking for .gzkit or src/gzkit.\"\"\"
                current = start
                while current != current.parent:
                    if (current / ".gzkit").is_dir() or (current / "src" / "gzkit").is_dir():
                        return current
                    current = current.parent
                return start


            def main() -> None:
                \"\"\"Route approved OBPI plans into the pipeline.\"\"\"
                try:
                    input_data = json.load(sys.stdin)
                except json.JSONDecodeError:
                    sys.exit(0)

                project_root = find_project_root(Path(input_data.get("cwd", os.getcwd())).resolve())
                sys.path.insert(0, str(project_root / "src"))

                try:
                    from gzkit.pipeline_runtime import (
                        load_plan_audit_receipt,
                        pipeline_plans_dir,
                        pipeline_router_message,
                    )
                except Exception:
                    sys.exit(0)

                plans_dir = pipeline_plans_dir(project_root)
                if not plans_dir.is_dir():
                    sys.exit(0)

                receipt_state, _warnings, receipt = load_plan_audit_receipt(plans_dir, "")
                if receipt is None or receipt_state != "pass":
                    sys.exit(0)

                obpi_id = str(receipt.get("obpi_id") or "")
                if not obpi_id:
                    sys.exit(0)

                print(pipeline_router_message(obpi_id))
                sys.exit(0)


            if __name__ == "__main__":
                main()
            """
    )


def _pipeline_gate_script() -> str:
    """Return the pipeline gate hook script."""
    return dedent(
        """\
            #!/usr/bin/env python3
            \"\"\"Pipeline Gate Hook.

            PreToolUse hook on Write|Edit that blocks implementation file writes
            under `src/` and `tests/` for a governed OBPI whose pipeline is not
            active. The OBPI is identified by either a passing plan-audit
            receipt (plan-mode path) or an OBPI lock held by the current agent
            (GHI #606 — closes the never-entered-plan bypass). Blocking is
            scoped to the OBPI's `## Allowed Paths`.

            Exit codes:
              0 - Allow operation
              2 - Block operation (pipeline not invoked)
            \"\"\"

            import json
            import os
            import re
            import sys
            from pathlib import Path
            from typing import TYPE_CHECKING

            if TYPE_CHECKING:
                from collections.abc import Callable


            def resolve_repo_path(cwd: str, file_path: str) -> str | None:
                \"\"\"Resolve a tool file path into a repo-relative POSIX path.\"\"\"
                if not cwd or not file_path:
                    return None

                try:
                    cwd_path = Path(cwd).resolve()
                    target = Path(file_path)
                    if not target.is_absolute():
                        target = cwd_path / target
                    rel_path = target.resolve().relative_to(cwd_path)
                except (OSError, TypeError, ValueError):
                    return None

                return rel_path.as_posix()


            def find_project_root(start: Path) -> Path:
                \"\"\"Find the project root by looking for .gzkit or src/gzkit.\"\"\"
                current = start
                while current != current.parent:
                    if (current / ".gzkit").is_dir() or (current / "src" / "gzkit").is_dir():
                        return current
                    current = current.parent
                return start


            def _is_path_within_scope(rel_path: str, allowed_paths: list[str]) -> bool:
                \"\"\"Check if rel_path falls within any of the OBPI's allowed paths (#127).\"\"\"
                for allowed in allowed_paths:
                    clean = allowed.rstrip("/").replace("/**", "")
                    if rel_path == clean or rel_path.startswith(clean + "/"):
                        return True
                return False


            def _extract_allowed_paths_from_brief(brief_path: Path) -> list[str]:
                \"\"\"Extract allowed paths from an OBPI brief file (#127).\"\"\"
                try:
                    content = brief_path.read_text(encoding="utf-8")
                except OSError:
                    return []
                match = re.search(
                    r"^## Allowed Paths\\s*$([\\s\\S]*?)(?:^## |\\Z)",
                    content,
                    flags=re.MULTILINE,
                )
                if not match:
                    return []
                paths: list[str] = []
                for line in match.group(1).splitlines():
                    stripped = line.strip()
                    if not stripped.startswith("-"):
                        continue
                    backticked = re.findall(r"`([^`]+)`", stripped)
                    candidates = backticked or [re.sub(r"^-+\\s*", "", stripped).split(" - ", 1)[0]]
                    for candidate in candidates:
                        normalized = candidate.strip().replace("\\\\", "/")
                        if normalized and " " not in normalized:
                            paths.append(normalized)
                return paths


            def _refuse_if(refusal: str | None) -> None:
                \"\"\"Exit 2 with a fence's refusal on stderr, when there is one.\"\"\"
                if refusal not in {None, ""}:
                    sys.stderr.write(refusal + "\\n")
                    sys.exit(2)


            def _fence_refusal(
                check: Callable[[Path, str], str | None],
                is_production_path: Callable[[str], bool],
                project_root: Path,
                rel_path: str,
            ) -> str | None:
                \"\"\"Run a fence check, holding a production write when the check itself raises.

                A check that raises would exit this hook 1, which Claude Code reads as a
                non-blocking error, so the write would land; the fence fails closed instead,
                as on an unreadable ledger (RP-12 rulings 148 and 157).

                Returns:
                    The check's refusal; a hold naming the crash for a production path the
                    check could not judge; or None.

                \"\"\"
                try:
                    return check(project_root, rel_path)
                except Exception as exc:  # a crash here must hold the write, never pass it
                    if not is_production_path(rel_path):
                        return None
                    return (
                        f"BLOCKED: `{rel_path}` is a production write.\\n\\n"
                        f"WHY: the work-package fence check raised {type(exc).__name__}: {exc}, "
                        "so no fence can be read; a crash here would let the write land, so it is "
                        "held, failing closed as on an unreadable ledger (RP-12 rulings 148 and "
                        "157).\\n\\n"
                        "NEXT STEP: run `uv run gz validate --ledger`, repair what it names, and "
                        "write again; if the ledger reads clean, the crash is a defect in the fence, "
                        "filed through `/ghi-author`. Do not work around this gate (AGENTS.md § "
                        "Behavior Rules: a blocking hook is diagnosed, never worked around). "
                        "`tests/**` stays open."
                    )


            def main() -> None:
                \"\"\"Gate implementation writes until the pipeline is active.\"\"\"
                try:
                    input_data = json.load(sys.stdin)
                except json.JSONDecodeError:
                    sys.exit(0)

                tool_input = input_data.get("tool_input", {})
                rel_path = resolve_repo_path(
                    input_data.get("cwd", os.getcwd()),
                    tool_input.get("file_path", ""),
                )
                if rel_path is None or not rel_path.startswith(("src/", "tests/")):
                    sys.exit(0)

                project_root = find_project_root(Path(input_data.get("cwd", os.getcwd())).resolve())
                sys.path.insert(0, str(project_root / "src"))

                try:
                    from gzkit.pipeline_runtime import (
                        agent_held_obpi_ids,
                        extract_brief_status,
                        find_obpi_brief,
                        load_plan_audit_receipt,
                        marker_matches,
                        pipeline_gate_message,
                        pipeline_marker_paths,
                        pipeline_plans_dir,
                    )

                    # The post-Stage-2 rule is imported, never redefined here: a
                    # second copy would drift from the pre-commit guard that shares
                    # it, and this hook is the arm Bash writes bypass (GHI #844).
                    from gzkit.pipeline_stage_fence import (
                        is_production_path,
                        marker_stage,
                        pinned_write_refusal,
                        post_authoring_message,
                        refuses_production_write,
                        work_package_write_refusal,
                    )
                except Exception:
                    sys.exit(0)

                # An open MX marker, the hangar or safe mode, lowers this gate to
                # advisory with every other guard outside the floor; the hard-gate
                # exit re-runs it at full strength (operator ruling 2026-10-17, R6).
                # A frozen order's footprint and a stop's hold are held before that
                # demotion: tags and repair stops exist only while an MX session is
                # open, so a demoted check would never refuse where it is needed
                # (RP-12 rulings 146 and 230).
                try:
                    from gzkit.mx import checkpoint as _checkpoint
                except ImportError:
                    _checkpoint = None
                # An advisory reading that raises is the condition unread, so the full
                # fence below runs rather than the hook exiting 1 and passing the write
                # (RP-12 ruling 163).
                try:
                    advisory = _checkpoint is not None and _checkpoint.is_advisory(
                        "pipeline-gate", project_root
                    )
                except Exception:
                    advisory = False
                if _checkpoint is not None and advisory:
                    _refuse_if(
                        _fence_refusal(
                            pinned_write_refusal, is_production_path, project_root, rel_path
                        )
                    )
                    print(_checkpoint.demote_notice("pipeline-gate"), file=sys.stderr)
                    sys.exit(0)

                # A blocked, accepted or stopped work package fences the tree, and
                # a frozen order its sealed footprint, so a write here cannot dodge
                # `gz wp dispatch` or commencement (GHI #1206; RP-12 ruling 116). The
                # fence is read once on either branch.
                _refuse_if(
                    _fence_refusal(
                        work_package_write_refusal, is_production_path, project_root, rel_path
                    )
                )

                plans_dir = pipeline_plans_dir(project_root)
                docs_root = project_root / "docs"

                # Collect governing OBPI ids from both arming paths.
                candidates: list[str] = []

                # Arm A (GHI-127): a passing plan-audit receipt names the OBPI.
                if plans_dir.is_dir():
                    receipt_state, _warnings, receipt = load_plan_audit_receipt(plans_dir, "")
                    if receipt is not None and receipt_state == "pass":
                        receipt_obpi = str(receipt.get("obpi_id") or "")
                        if receipt_obpi:
                            candidates.append(receipt_obpi)

                # Arm B (GHI #606): an OBPI lock held by THIS agent, whether or
                # not plan mode was ever entered — closes the never-entered-plan
                # bypass the receipt-keyed arm cannot see.
                for locked_obpi in agent_held_obpi_ids(project_root):
                    if locked_obpi and locked_obpi not in candidates:
                        candidates.append(locked_obpi)

                for obpi_id in candidates:
                    brief_path = find_obpi_brief(docs_root, obpi_id)
                    if brief_path is not None:
                        brief_status = extract_brief_status(brief_path)
                        if brief_status is not None and brief_status.lower() == "completed":
                            continue

                        # Scope enforcement to the OBPI's allowed paths.
                        allowed_paths = _extract_allowed_paths_from_brief(brief_path)
                        if allowed_paths and not _is_path_within_scope(rel_path, allowed_paths):
                            continue

                    obpi_marker, legacy_marker = pipeline_marker_paths(plans_dir, obpi_id)
                    active_marker = None
                    if marker_matches(obpi_marker, obpi_id):
                        active_marker = obpi_marker
                    elif marker_matches(legacy_marker, obpi_id):
                        active_marker = legacy_marker

                    if active_marker is not None:
                        # An active marker arms the pipeline; it does NOT attest that
                        # Stage 2 ran. Production authoring is refused once the marker
                        # moves past the authoring stage. Tests stay open.
                        stage = marker_stage(active_marker)
                        if refuses_production_write(stage, rel_path):
                            print(
                                post_authoring_message(obpi_id, str(stage), rel_path),
                                file=sys.stderr,
                            )
                            sys.exit(2)
                        continue

                    # In scope, not completed, no active marker: freeform
                    # implementation of a governed OBPI. Block with recovery prose.
                    print(pipeline_gate_message(obpi_id), file=sys.stderr)
                    sys.exit(2)

                sys.exit(0)


            if __name__ == "__main__":
                main()
            """
    )
