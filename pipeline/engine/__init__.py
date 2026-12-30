"""Portolago deterministic engineering layer.

Complements the epistemic canon (pipeline/vision/canon.py) and workbench
(pipeline/vision/bench.py) with reusable, library-backed modules for:

- photogrammetry: OpenCV RANSAC resection, radial distortion, covariance, leverage & triangulation
- mesh_audit: deterministic BVH / trimesh ground-contact, manifold & Unreal-readiness linting
- gis: pyproj coordinate transforms and QGIS-ready GeoPackage / GeoJSON canon exports
- scene_graph: modular linked-asset / OpenUSD assembly and incremental build caching
- coordination: structured agent state board, blind-seal verifier, and log rotation
- gpu_queue: crash-safe OS flock GPU scheduler and resumable render-shard planner
"""
