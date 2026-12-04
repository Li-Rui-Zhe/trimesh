import json

import numpy as np

import trimesh
from trimesh.visual.material import PBRMaterial


def test_shared_material_is_hashed_once_per_export():
    class CountingMaterial(PBRMaterial):
        calls = 0

        def __hash__(self):
            self.calls += 1
            return super().__hash__()

    shared, equivalent = (CountingMaterial(roughnessFactor=0.7) for _ in range(2))
    scene = trimesh.Scene()
    for index, material in enumerate([shared, equivalent, shared, equivalent]):
        mesh = trimesh.creation.box()
        mesh.visual = trimesh.visual.TextureVisuals(
            uv=np.zeros((len(mesh.vertices), 2)), material=material
        )
        scene.add_geometry(mesh, geom_name=f"piece{index}")

    def indices():
        exported = scene.export(file_type="gltf")
        tree = json.loads(exported["model.gltf"])
        return [mesh["primitives"][0]["material"] for mesh in tree["meshes"]]

    assert indices() == [0, 0, 0, 0]
    assert (shared.calls, equivalent.calls) == (1, 1)
    shared.roughnessFactor = 0.3
    assert indices() == [0, 1, 0, 1]
    assert (shared.calls, equivalent.calls) == (2, 2)
