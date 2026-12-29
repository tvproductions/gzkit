"""Negative controls for the one-home terms scope, the term half of RP-0002's witness.

The refuse claim plants a definition of every member of the requirements model § 13's
vocabulary, each level and record of § 13.1's level table and each kind's form of § 13.2,
in a live page, and the gate must catch each. The admit claim plants one definition the
baseline holds, and the gate must pass it.

The population is read from the declaring surface by this module's own parser, never
through ``one_home_terms.read_home_vocabulary``: a population derived from the witness's
reader narrows whenever the witness does, and proves nothing (GHI #1007). It reads the
model of the project the floor runs in (``gz check`` runs at the project root), so a row
added to § 13.1 or § 13.2 joins the population the moment it is written.
"""

import json
import re
from pathlib import Path

from gzkit.enforcement import create_fixture_tempdir
from gzkit.registries import registry_path

MODEL_RELPATH = Path("docs") / "governance" / "ieee" / "requirements-model.md"
#: The live page a fixture defines its member in.
PLANTED_RELPATH = "docs/user/terms.md"

#: A small § 13 for a project that carries no requirements model, so the gate is still proven there.
_SAMPLE_MODEL = """# Requirements model

### 13. The taxonomy

#### 13.1 Levels

| Level | Construction | Repair |
|---|---|---|
| Story | Work package | Repair package |

#### 13.2 Identifiers

| Kind | Form | Minimum width | Record | Where it lives | Ruled by |
|---|---|---|---|---|---|
| `WP` | `WP-nnnn-<slug>` | 4 | work package | the catalog | W30 |

#### 13.5 Terms

**Retired terms.** *tranche* → repair or work order.
"""

_BACKTICKED = re.compile(r"`([^`]+)`")


def _table_rows(text: str, section: str, header: str) -> list[list[str]]:
    """Return the cells of each body row of the table under *header* in *section*."""
    start = text.find(section)
    if start < 0:
        return []
    lines = text[start:].splitlines()[1:]
    rows: list[list[str]] = []
    seen_header = False
    for line in lines:
        if line.startswith("#### "):
            break
        if not seen_header:
            seen_header = line.startswith(header)
            continue
        if line.startswith("|---"):
            continue
        if not line.startswith("|"):
            break
        rows.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    return rows


def _model_text() -> str:
    """Return the project's requirements model, or the sample where the project has none."""
    model = Path.cwd() / MODEL_RELPATH
    return model.read_text(encoding="utf-8") if model.is_file() else _SAMPLE_MODEL


def one_home_population() -> list[str]:
    """Return § 13.1's levels and records and § 13.2's forms, from the live model.

    Returns:
        Each level and record name as § 13.1 writes it, then each kind's first form,
        de-duplicated in order.

    """
    text = _model_text()
    members: list[str] = []
    for cells in _table_rows(text, "#### 13.1 ", "| Level |"):
        members.append(cells[0])
        members.extend(cell.split(",")[0].strip() for cell in cells[1:3])
    for cells in _table_rows(text, "#### 13.2 ", "| Kind |"):
        forms = _BACKTICKED.findall(cells[1])
        if forms:
            members.append(f"`{forms[0]}`")
    return list(dict.fromkeys(members))


def _root(slug: str, definition: str, baseline_rows: list[dict[str, object]]) -> Path:
    root = create_fixture_tempdir(prefix=f"gzkit-qc-nc-{slug}-")
    model = _model_text()
    baseline = {"_doc": "Negative-control fixture (RP-0002).", "sites": baseline_rows}
    for path, content in (
        (root / MODEL_RELPATH, model),
        (root / PLANTED_RELPATH, f"# Terms\n\n{definition}\n"),
        (registry_path(root, "one_home_terms_baseline.json"), json.dumps(baseline)),
    ):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")
    return root


def build_defined_member(member: str) -> Path:
    """Define *member* in a live page the baseline does not hold — the gate MUST fire.

    Returns:
        Path of the fixture project root.

    """
    return _root("one-home-terms", f"| {member} | a meaning written outside the home |", [])


def build_baselined_definition() -> Path:
    """Define a term in a live page the baseline holds — the gate MUST admit it.

    Returns:
        Path of the fixture project root.

    """
    row = {"file": PLANTED_RELPATH, "term": "work package", "sites": 1}
    return _root("one-home-terms-baselined", "| Work package | a bundle of tasks |", [row])
