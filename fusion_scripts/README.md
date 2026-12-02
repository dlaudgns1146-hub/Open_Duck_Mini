# Fusion import helpers

These scripts turn the URDF model in `mini_bdx/robots/open_duck_mini_v2` into
world-positioned STL meshes that can be imported into Autodesk Fusion.

Run order:

1. From `mini_bdx/robots/open_duck_mini_v2`:
   `python ../../../fusion_scripts/links.py ../../../fusion_scripts/place.py`
   writes `fusion_placement.json` (per-link transforms) at the repo root.
2. From the repo root: `python fusion_scripts/bake.py`
   writes `fusion_meshes/*.stl` and `fusion_baked.json`.
   Meshes are in cm, posed at zero joint angles, shifted up 19.62 cm so the feet sit on z = 0.
   Each STS3215 servo (case + horns) is merged into one mesh.
3. In Fusion, import every file listed in `fusion_baked.json` with
   `component.meshBodies.add(path, MeshUnits.CentimeterMeshUnit)`, one component per link.

`fusion_placement.json` and `fusion_baked.json` hold absolute paths from the machine
that generated them; regenerate them on a new machine.
