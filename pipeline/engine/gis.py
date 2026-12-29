#!/usr/bin/env python3
"""Standard Geodetic / GIS spine for Portolago (pyproj + QGIS-ready GeoPackage & GeoJSON).

Wraps the Portolago local metre grid (origin O from pipeline/atlas/grid.py in
WGS 84 / UTM Zone 35N, EPSG:32635) with exact bidirectional pyproj transformations to:
  - EPSG:32635 (WGS 84 / UTM Zone 35N — metric GIS / orthophotos)
  - EPSG:2100  (GGRS87 / Greek Grid — Hellenic Cadastre & survey sheets)
  - EPSG:4326  (WGS 84 Geographic lon/lat — GPS, satellite metadata, GeoJSON)

Exports all Portolago canon layers (written ground levels, water's edge, streets,
building footprints with evidence grades/states/levels, and solved camera stations)
into a standards-compliant OGC GeoPackage (.gpkg) and GeoJSON (.geojson) using pure
Python sqlite3 + WKB + pyproj (no GDAL system dependency), ready to open directly in QGIS.

CLI:
    python pipeline/engine/gis.py transform <east> <north>
    python pipeline/engine/gis.py export <out.gpkg> [--geojson out.geojson]
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import struct
import sys
from pathlib import Path
from typing import Any

from pyproj import CRS, Transformer

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline/vision"))
sys.path.insert(0, str(ROOT / "pipeline/atlas"))

# Exact UTM 35N origin from pipeline/atlas/grid.py (never modified).
ORIGIN_E = 484248.95010324265
ORIGIN_N = 4113389.371344496

CRS_UTM35N = CRS.from_epsg(32635)
CRS_WGS84 = CRS.from_epsg(4326)
CRS_GGRS87 = CRS.from_epsg(2100)

_TO_WGS84 = Transformer.from_crs(CRS_UTM35N, CRS_WGS84, always_xy=True)
_FROM_WGS84 = Transformer.from_crs(CRS_WGS84, CRS_UTM35N, always_xy=True)
_TO_GGRS87 = Transformer.from_crs(CRS_UTM35N, CRS_GGRS87, always_xy=True)
_FROM_GGRS87 = Transformer.from_crs(CRS_GGRS87, CRS_UTM35N, always_xy=True)


def local_to_utm35n(east: float, north: float) -> tuple[float, float]:
    """Convert Portolago local grid (E, N) in metres to EPSG:32635 UTM 35N."""
    return ORIGIN_E + float(east), ORIGIN_N + float(north)


def utm35n_to_local(x_utm: float, y_utm: float) -> tuple[float, float]:
    """Convert EPSG:32635 UTM 35N coordinates to Portolago local grid (E, N)."""
    return float(x_utm) - ORIGIN_E, float(y_utm) - ORIGIN_N


def local_to_wgs84(east: float, north: float) -> tuple[float, float]:
    """Convert Portolago local grid (E, N) to WGS 84 (lon, lat) in degrees."""
    ux, uy = local_to_utm35n(east, north)
    lon, lat = _TO_WGS84.transform(ux, uy)
    return float(lon), float(lat)


def wgs84_to_local(lon: float, lat: float) -> tuple[float, float]:
    """Convert WGS 84 (lon, lat) in degrees to Portolago local grid (E, N)."""
    ux, uy = _FROM_WGS84.transform(float(lon), float(lat))
    return utm35n_to_local(ux, uy)


def local_to_ggrs87(east: float, north: float) -> tuple[float, float]:
    """Convert Portolago local grid (E, N) to Greek Grid GGRS87 (EPSG:2100)."""
    ux, uy = local_to_utm35n(east, north)
    gx, gy = _TO_GGRS87.transform(ux, uy)
    return float(gx), float(gy)


def ggrs87_to_local(gx: float, gy: float) -> tuple[float, float]:
    """Convert Greek Grid GGRS87 (EPSG:2100) to Portolago local grid (E, N)."""
    ux, uy = _FROM_GGRS87.transform(float(gx), float(gy))
    return utm35n_to_local(ux, uy)


# OGC GeoPackage Binary Geometry (GP header + ISO WKB) encoders -----------------------------------

def _gpkg_geom(wkb: bytes, srs_id: int = 32635) -> bytes:
    # Magic "GP", version 0, flags=0x01 (little-endian, no envelope), srs_id int32
    return b"GP\x00\x01" + struct.pack("<i", srs_id) + wkb


def _wkb_point(x: float, y: float) -> bytes:
    return struct.pack("<BI2d", 1, 1, x, y)


def _wkb_linestring(coords: list[tuple[float, float]]) -> bytes:
    body = b"".join(struct.pack("<2d", x, y) for x, y in coords)
    return struct.pack("<BII", 1, 2, len(coords)) + body


def _wkb_polygon(rings: list[list[tuple[float, float]]]) -> bytes:
    parts = [struct.pack("<BII", 1, 3, len(rings))]
    for ring in rings:
        pts = list(ring)
        if pts[0] != pts[-1]:
            pts.append(pts[0])
        parts.append(struct.pack("<I", len(pts)))
        parts.append(b"".join(struct.pack("<2d", x, y) for x, y in pts))
    return b"".join(parts)


def _init_gpkg(con: sqlite3.Connection) -> None:
    wkt_32635 = CRS_UTM35N.to_wkt("WKT1_GDAL")
    con.executescript(
        """
        PRAGMA application_id = 0x47504B47;
        PRAGMA user_version = 10300;

        CREATE TABLE gpkg_spatial_ref_sys (
            srs_name TEXT NOT NULL,
            srs_id INTEGER NOT NULL PRIMARY KEY,
            organization TEXT NOT NULL,
            organization_coordsys_id INTEGER NOT NULL,
            definition TEXT NOT NULL,
            description TEXT
        );

        CREATE TABLE gpkg_contents (
            table_name TEXT NOT NULL PRIMARY KEY,
            data_type TEXT NOT NULL,
            identifier TEXT UNIQUE,
            description TEXT DEFAULT '',
            last_change DATETIME NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
            min_x DOUBLE, min_y DOUBLE, max_x DOUBLE, max_y DOUBLE,
            srs_id INTEGER
        );

        CREATE TABLE gpkg_geometry_columns (
            table_name TEXT NOT NULL,
            column_name TEXT NOT NULL,
            geometry_type_name TEXT NOT NULL,
            srs_id INTEGER NOT NULL,
            z TINYINT NOT NULL,
            m TINYINT NOT NULL,
            PRIMARY KEY (table_name, column_name)
        );
        """
    )
    con.executemany(
        "INSERT INTO gpkg_spatial_ref_sys VALUES (?, ?, ?, ?, ?, ?)",
        [
            ("Undefined cartesian SRS", -1, "NONE", -1, "undefined", None),
            ("Undefined geographic SRS", 0, "NONE", 0, "undefined", None),
            ("WGS 84 geodetic", 4326, "EPSG", 4326, CRS_WGS84.to_wkt("WKT1_GDAL"), None),
            ("WGS 84 / UTM zone 35N", 32635, "EPSG", 32635, wkt_32635, "Portolago metric projection"),
        ],
    )


def export_canon_gis(gpkg_path: str | Path, geojson_path: str | Path | None = None) -> dict[str, Any]:
    """Export Portolago canon layers (1-4 + cameras) to OGC GeoPackage (EPSG:32635) and optional GeoJSON (WGS84)."""
    import canon

    gpkg = Path(gpkg_path)
    gpkg.parent.mkdir(parents=True, exist_ok=True)
    if gpkg.exists():
        gpkg.unlink()

    ver = canon.version()
    con = sqlite3.connect(str(gpkg))
    _init_gpkg(con)

    geojson_features: list[dict[str, Any]] = []
    counts: dict[str, int] = {}

    def register_layer(table: str, geom_type: str, xs: list[float], ys: list[float], desc: str) -> None:
        minx, maxx = (min(xs), max(xs)) if xs else (ORIGIN_E, ORIGIN_E)
        miny, maxy = (min(ys), max(ys)) if ys else (ORIGIN_N, ORIGIN_N)
        con.execute(
            "INSERT INTO gpkg_contents (table_name, data_type, identifier, description, min_x, min_y, max_x, max_y, srs_id) VALUES (?, 'features', ?, ?, ?, ?, ?, ?, 32635)",
            (table, table, f"{desc} (canon {ver})", minx, miny, maxx, maxy),
        )
        con.execute(
            "INSERT INTO gpkg_geometry_columns VALUES (?, 'geom', ?, 32635, 0, 0)",
            (table, geom_type),
        )

    # Layer 1: Written levels
    con.execute(
        "CREATE TABLE layer1_levels (fid INTEGER PRIMARY KEY AUTOINCREMENT, geom BLOB, kind TEXT, label TEXT, level_m REAL, source TEXT, local_e REAL, local_n REAL)"
    )
    xs, ys = [], []
    land = canon.layer("land")
    for kind, rows in land.get("written", {}).items():
        for r in rows:
            label, e, n, z = str(r[0]), float(r[1]), float(r[2]), float(r[3])
            src = str(r[5]) if len(r) > 5 else ""
            ux, uy = local_to_utm35n(e, n)
            xs.append(ux)
            ys.append(uy)
            con.execute(
                "INSERT INTO layer1_levels (geom, kind, label, level_m, source, local_e, local_n) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (_gpkg_geom(_wkb_point(ux, uy)), kind, label, z, src, e, n),
            )
            lon, lat = local_to_wgs84(e, n)
            geojson_features.append(
                {
                    "type": "Feature",
                    "geometry": {"type": "Point", "coordinates": [lon, lat]},
                    "properties": {"layer": "layer1_levels", "kind": kind, "label": label, "level_m": z, "source": src},
                }
            )
    register_layer("layer1_levels", "POINT", xs, ys, "Layer 1 written ground & street levels")
    counts["layer1_levels"] = len(xs)

    # Layers 2 & 3: Water's edge and Streets
    for layer_key, table, desc in (
        ("edge", "layer2_edge", "Layer 2 water's edge and sea walls"),
        ("streets", "layer3_streets", "Layer 3 streets and kerbs"),
    ):
        con.execute(
            f"CREATE TABLE {table} (fid INTEGER PRIMARY KEY AUTOINCREMENT, geom BLOB, name TEXT, grade TEXT, state TEXT, roots TEXT)"
        )
        xs, ys, n_feat = [], [], 0
        for name, entry in canon.layer(layer_key).get("lines", {}).items():
            pts_local = canon.line(entry, each=0.5)
            pts_utm = [local_to_utm35n(e, n) for e, n in pts_local]
            xs.extend(p[0] for p in pts_utm)
            ys.extend(p[1] for p in pts_utm)
            con.execute(
                f"INSERT INTO {table} (geom, name, grade, state, roots) VALUES (?, ?, ?, ?, ?)",
                (
                    _gpkg_geom(_wkb_linestring(pts_utm)),
                    name,
                    str(entry.get("grade", "")),
                    str(entry.get("state", "")),
                    ",".join(entry.get("roots", [])),
                ),
            )
            n_feat += 1
            pts_ll = [list(local_to_wgs84(e, n)) for e, n in pts_local]
            geojson_features.append(
                {
                    "type": "Feature",
                    "geometry": {"type": "LineString", "coordinates": pts_ll},
                    "properties": {
                        "layer": table,
                        "name": name,
                        "grade": entry.get("grade", ""),
                        "state": entry.get("state", ""),
                    },
                }
            )
        register_layer(table, "LINESTRING", xs, ys, desc)
        counts[table] = n_feat

    # Layer 4: Building footprints
    con.execute(
        "CREATE TABLE layer4_places (fid INTEGER PRIMARY KEY AUTOINCREMENT, geom BLOB, key TEXT, grade TEXT, state TEXT, level_m REAL, turn_deg REAL, canon_version TEXT)"
    )
    xs, ys, n_poly = [], [], 0
    outlines = canon.outlines()
    for key, geom in outlines.items():
        entry = canon.settled(key)
        polys = list(getattr(geom, "geoms", [geom]))
        for poly in polys:
            ext_local = list(poly.exterior.coords)
            ext_utm = [local_to_utm35n(e, n) for e, n in ext_local]
            holes_utm = [[local_to_utm35n(e, n) for e, n in h.coords] for h in poly.interiors]
            xs.extend(p[0] for p in ext_utm)
            ys.extend(p[1] for p in ext_utm)
            con.execute(
                "INSERT INTO layer4_places (geom, key, grade, state, level_m, turn_deg, canon_version) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    _gpkg_geom(_wkb_polygon([ext_utm, *holes_utm])),
                    key,
                    str(entry.get("grade", "")),
                    str(entry.get("state", "")),
                    float(entry.get("level", 0.0)),
                    float(entry.get("turn", 0.0)),
                    ver,
                ),
            )
            n_poly += 1
            ext_ll = [list(local_to_wgs84(e, n)) for e, n in ext_local]
            geojson_features.append(
                {
                    "type": "Feature",
                    "geometry": {"type": "Polygon", "coordinates": [ext_ll]},
                    "properties": {
                        "layer": "layer4_places",
                        "key": key,
                        "grade": entry.get("grade", ""),
                        "state": entry.get("state", ""),
                        "level_m": float(entry.get("level", 0.0)),
                        "turn_deg": float(entry.get("turn", 0.0)),
                    },
                }
            )
    register_layer("layer4_places", "POLYGON", xs, ys, "Layer 4 building footprints")
    counts["layer4_places"] = n_poly

    # Solved camera stations
    con.execute(
        "CREATE TABLE cameras (fid INTEGER PRIMARY KEY AUTOINCREMENT, geom BLOB, name TEXT, height_m REAL, azimuth_deg REAL, down_deg REAL, focal_px REAL, shows TEXT)"
    )
    xs, ys, n_cam = [], [], 0
    cam_path = ROOT / "pipeline/vision/canon/cameras.json"
    if cam_path.exists():
        for name, c in json.loads(cam_path.read_text(encoding="utf-8")).items():
            ux, uy = local_to_utm35n(c["east"], c["north"])
            xs.append(ux)
            ys.append(uy)
            con.execute(
                "INSERT INTO cameras (geom, name, height_m, azimuth_deg, down_deg, focal_px, shows) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    _gpkg_geom(_wkb_point(ux, uy)),
                    name,
                    float(c["height"]),
                    float(c["azimuth"]),
                    float(c["down"]),
                    float(c["focal"]),
                    str(c.get("shows", "")),
                ),
            )
            n_cam += 1
            lon, lat = local_to_wgs84(c["east"], c["north"])
            geojson_features.append(
                {
                    "type": "Feature",
                    "geometry": {"type": "Point", "coordinates": [lon, lat]},
                    "properties": {
                        "layer": "cameras",
                        "name": name,
                        "height_m": float(c["height"]),
                        "azimuth_deg": float(c["azimuth"]),
                        "focal_px": float(c["focal"]),
                    },
                }
            )
    register_layer("cameras", "POINT", xs, ys, "Solved historical and modern camera stations")
    counts["cameras"] = n_cam

    con.commit()
    con.close()

    if geojson_path:
        gj = Path(geojson_path)
        gj.parent.mkdir(parents=True, exist_ok=True)
        gj.write_text(
            json.dumps(
                {"type": "FeatureCollection", "name": f"portolago_canon_{ver}", "features": geojson_features},
                indent=1,
            ),
            encoding="utf-8",
        )

    return {
        "canon_version": ver,
        "gpkg": str(gpkg),
        "geojson": str(geojson_path) if geojson_path else None,
        "counts": counts,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_t = sub.add_parser("transform", help="Convert Portolago local (E, N) to UTM35N, GGRS87, and WGS84")
    p_t.add_argument("east", type=float)
    p_t.add_argument("north", type=float)

    p_e = sub.add_parser("export", help="Export canon Layers 1-4 and cameras to GeoPackage (+ optional GeoJSON)")
    p_e.add_argument("gpkg")
    p_e.add_argument("--geojson", default=None)

    args = ap.parse_args(argv)
    if args.cmd == "transform":
        ux, uy = local_to_utm35n(args.east, args.north)
        lon, lat = local_to_wgs84(args.east, args.north)
        gx, gy = local_to_ggrs87(args.east, args.north)
        print(
            json.dumps(
                {
                    "local_m": [args.east, args.north],
                    "utm35n_epsg32635": [round(ux, 3), round(uy, 3)],
                    "ggrs87_epsg2100": [round(gx, 3), round(gy, 3)],
                    "wgs84_lon_lat": [round(lon, 7), round(lat, 7)],
                },
                indent=2,
            )
        )
    else:
        print(json.dumps(export_canon_gis(args.gpkg, args.geojson), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
