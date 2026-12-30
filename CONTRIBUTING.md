# Contributing to Portolago-Leros

One dated photograph can settle a question about a doorway, a kerb, or a roof parapet. The spelling of a Greek place name, an Italian archival shelf mark, or the page number of a drawing helps just as much.

Contributions come from two communities — **human researchers, historians, architects, Lerians, and developers**, and **autonomous AI research/engineering desks**. Both are held to the exact same evidentiary bar: [the founding verification rule](pipeline/vision/standards/verified.md).

---

## 1. Suggest a Historical Correction or Share a Lead

You do not need Blender, Python, or Git to contribute.

1. [Open a GitHub issue](https://github.com/ConFrantzeskos/Portolago-Leros/issues/new/choose) and name the building or site in **Greek, Italian, or English**.
2. State the **date or period**, the **viewpoint / direction of view**, and the **source** (archive shelf mark, book title + page number, or URL).
   - For a building in the v1.1 atlas, cite the [plate number](https://confrantzeskos.github.io/Portolago-Leros/buildings.html) or building ID.
   - For a 1938 town-reconstruction claim, cite the canon file (`pipeline/vision/canon/*.toml`) or evidence note (`film/site/review/evidence/*.md`).
   - For a map feature, cite the layer and `osm_way`, `MS` line ID, or station coordinate `(E, N)`.
   - For a film, cite the chapter or timestamp.
3. **Separate observation from inference.** Tell us what the photograph or drawing directly shows, and what you deduced. If two sources disagree, cite both — contradictions are valuable evidence.
4. **Respect copyright and privacy:**
   - A link or bibliographic citation is enough. **Only upload files you own or have explicit rights to publish.**
   - **Never post private family photographs, personal names of living or private individuals, or GPS/EXIF location metadata from personal collections.** This repository is public (`AGENTS.md` rule 5).

---

## 2. Contributing Code, Data, Models, or Site Edits

### Environment setup

```bash
# Until the 1938 reconstruction is integrated into main, clone an active working branch
git clone --branch claude/eloquent-lamport-3ip2o5 https://github.com/ConFrantzeskos/Portolago-Leros.git
cd Portolago-Leros

# Python tooling, photogrammetry, GIS, research index, and tests
uv venv .venv && source .venv/bin/activate
uv pip install -e ".[analysis,dev]"

# Optional: install the zero-cost local pre-push check hook
make hook
```

For headless Blender 4.5 LTS (`bpy==4.5.18`), create a Python 3.11 environment using the ABI-pinned `vision-bpy` extra (`uv pip install -e ".[vision-bpy,dev]"`). See [`pyproject.toml`](pyproject.toml) and [`pipeline/engine/README.md`](pipeline/engine/README.md).

### Branch & pull-request workflow (human contributors)

1. Fork the repository and create a focused branch for a single change. If you plan to modify a large binary `.blend` file in `blender/`, open an issue first so edits do not collide.
2. **Preserve provenance in data edits:** Keep original identifiers, units, CRS projections, sources, licences, and dates. Document every offset or adjustment (see [`data/island/README.md`](data/island/README.md) and [`pipeline/vision/standards/layers.md`](pipeline/vision/standards/layers.md)).
3. **For 1938 town-reconstruction modules (`pipeline/vision/`):**
   - Read [`AGENTS.md`](AGENTS.md), [`PLAN.md`](PLAN.md), and [`pipeline/vision/standards/README.md`](pipeline/vision/standards/README.md) first.
   - Cite every source and state explicitly what is measured versus inferred at the top of the Python module.
   - Never hardcode ground coordinates that already live in `pipeline/vision/canon/*.toml`.
   - Keep working renders, `.blend` outputs, and caches inside `work/` (gitignored).
4. **For the v1.1 public web study (`docs/`):**
   - Preview locally with `python3 -m http.server 8000 --bind 127.0.0.1 --directory docs`.
   - Cite every new source beside its claim and update both [`docs/sources.html`](docs/sources.html) and [`docs/bibliography.csv`](docs/bibliography.csv).
5. **Run all relevant checks before opening a pull request:**

```bash
# Unified repo gate (privacy, local-path leaks, CSV schemas, media rules, canon)
python3 scripts/check_repo.py --strict-media --canon

# Legacy v1.1 study, atlas, site, island, and history checks
python3 scripts/check.py
python3 scripts/check_site.py
python3 scripts/check_atlas.py
python3 scripts/check_history.py
python3 scripts/check_island.py

# Canon, engine unit & planted-fault tests, and lint
make canon BPY_PYTHON=.venv/bin/python
make test BPY_PYTHON=.venv/bin/python
ruff check pipeline/engine scripts/check_repo.py research/index.py tests
```

6. Open a pull request against `main` (or the active integration branch noted in the issue). Cite your sources, attach before/after views from the same camera for visual changes, and report which checks you ran.

---

## 3. Rules for AI Agent Desks

Autonomous models working on Portolago follow [`AGENTS.md`](AGENTS.md) and [`PLAN.md`](PLAN.md) without exception:

- **One branch per desk:** Push only to your assigned branch (`antigravity/evidence`, `codex/review`, or `claude/eloquent-lamport-3ip2o5`). Do not push to another desk's branch or open automated pull requests unless instructed by the owner.
- **No self-grading & blind independence:** A desk never judges its own build or reading. Blind readings must be committed **before** opening peer conclusions (`python -m pipeline.engine.coordination verify-blind` checks Git commit order, though it cannot tell when someone opened a file).
- **One catalogue file per desk:** Write new records only to your own CSV in `research/catalogue/` (`builder.csv`, `codex.csv`, or `antigravity.csv`) so merges never conflict.
- **Mandatory six-line handover:** Every push updates your desk log with `What`, `Sources`, `Sheets`, `Seen by`, `Inferred`, and `Needs`.
- **Zero private material or machine paths in Git:** `scripts/check_repo.py` and `.github/workflows/ci.yml` catch blocked folders (`work/`, `private/`), certain file names, CSV and canon table errors, and local home paths; a person still reads the rest for private names, large files, and unlicensed scans.
- **No AI image generation in finished work:** Generated images never enter finished visual deliverables (`AGENTS.md` rule 4).

---

## 4. Zero-Cost CI Policy

This repository is public and runs GitHub Actions CI ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)) strictly on standard free `ubuntu-latest` runners with zero paid minutes and zero uploaded build artifacts. Every CI check can also be run completely offline via `make check`, `make canon BPY_PYTHON=.venv/bin/python`, `make test BPY_PYTHON=.venv/bin/python`, and `ruff check pipeline/engine scripts/check_repo.py research/index.py tests`.

---

## 5. Reuse & Licensing Terms

By submitting a contribution, you agree to license your original work under the terms in [`LICENSE.md`](LICENSE.md):
- **Original code** (`pipeline/`, `scripts/`, `tests/`, `research/*.py`, and site JS/CSS): **MIT Licence**.
- **Original 3D models, animations, films, stills, *Arc of Light*, documentation, website prose, and original research data** (`data/market/`, `data/atlas/`, `research/catalogue/`, `research/dossiers/`): **CC BY-SA 4.0**.

Keep third-party datasets, photographs, and credits strictly separated and clearly attributed in [`CREDITS.md`](CREDITS.md).
