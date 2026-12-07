"""The domain: gzkit's entities, value objects and domain services.

The first region of the hexagon to land (`docs/governance/hexagonal-architecture.md` § The
packages; `pyproject.toml` `[tool.py-gzkit.hexagon]` names it). It imports the kernel, Pydantic
and stdlib only, and has no outside access.
"""
