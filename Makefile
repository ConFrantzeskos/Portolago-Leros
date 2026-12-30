PYTHON ?= python3
# Give your own: make test BPY_PYTHON=path/to/python
BPY_PYTHON ?= $(if $(wildcard /tmp/bpy311/bin/python),/tmp/bpy311/bin/python,python3)

.PHONY: help check canon test index gpkg board hook

help:
	@echo "Portolago deterministic verification & engine targets:"
	@echo "  make check   - Run stdlib repo, CSV, TOML/JSON, privacy, catalogue & review checks"
	@echo "  make canon   - Run canon.py (53 planted-fault tests + 6-layer audit)"
	@echo "  make test    - Run pytest engine test suite (tests/)"
	@echo "  make index   - Compile SQLite FTS5 research database (work/research.db)"
	@echo "  make gpkg    - Export QGIS-ready GeoPackage & GeoJSON (work/portolago_canon.gpkg)"
	@echo "  make board   - Generate machine-readable agent coordination state (work/board.json)"
	@echo "  make hook    - Install local zero-cost git pre-push hook running scripts/check_repo.py"

check:
	$(PYTHON) scripts/check_repo.py --strict-media

canon:
	$(BPY_PYTHON) pipeline/vision/canon.py

test:
	$(BPY_PYTHON) -m pytest tests/

index:
	$(PYTHON) research/index.py build

gpkg:
	$(BPY_PYTHON) pipeline/engine/gis.py export work/portolago_canon.gpkg --geojson work/portolago_canon.geojson

board:
	$(PYTHON) pipeline/engine/coordination.py board --out work/board.json

hook:
	@set -e; h="$$(git rev-parse --git-path hooks/pre-push)"; mkdir -p "$$(dirname "$$h")"; \
	write_check_hook() { printf '#!/bin/sh\nset -e\npython3 scripts/check_repo.py --strict-media\n'; }; \
	if [ -e "$$h" ] || [ -L "$$h" ]; then \
		if [ ! -L "$$h" ] && [ -f "$$h" ] && [ -x "$$h" ] && write_check_hook | cmp -s - "$$h"; then exit 0; fi; \
		echo "Existing pre-push hook left intact. Check that it runs make check." >&2; exit 1; \
	fi; \
	set -C; write_check_hook > "$$h"; chmod +x "$$h"; echo "The check now runs before every push."
