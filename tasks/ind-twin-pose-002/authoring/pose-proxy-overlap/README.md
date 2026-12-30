# Diagnostic: the reference CAD poses are not collision-free

T-LESS PrimeSense test scene 14, frame 483, object 22. This uses the two reference poses in `tests/gt.json` (original BOP `scene_gt` indices 3 and 2) and the supplied CAD mesh `environment/assets/part.ply`. Source: [frozen T-LESS files](https://huggingface.co/datasets/bop-benchmark/tless/tree/5fd309a04476a842d93abfb584fba9ee7caecdf1); attribution and CC BY 4.0 terms are in the task NOTICE. Task revision: `a4efc61e468f9f195e5dfe54ef56da8afc7dda00`.

Place both copies at the annotated poses. In camera coordinates, the fixed point **(94, −34, 866) mm** is inside both CAD surfaces: winding numbers 1.000000 and 1.000000, nearest triangle distances 1.919143 and 5.238075 mm. All 31,815 undirected mesh edges occur twice with opposite orientation. The witness was selected *after inspecting the annotation*: one interior point suffices to refute the assertion that these posed CAD meshes do not overlap. It is not a blind observation or an independent pose estimate.

**Implication.** Rejecting every candidate with CAD-to-CAD intersection would reject the recorded reference itself. This is a property of the registered pose annotations and supplied geometric proxies; it is not proof of physical penetration in the recorded scene. It says neither that the true orientations are unidentifiable nor that a reversed answer should pass. Scoring remains the task’s original full-vertex criterion, not a collision check.

From the repository root, after placing this authoring folder in the task:

```sh
T=tasks/ind-twin-pose-002
python3 "$T/authoring/pose-proxy-overlap/check_witness.py" "$T"
```

The standalone script accepts any task-root path and needs only NumPy (tested: CPython 3.9.6, NumPy 1.26.4). It computes distances to all finite triangles in camera space and summed signed solid angle, without VTK, mesh downloads, network or model calls. `witness.json` is the actual output; last floating-point digits can vary by platform.
