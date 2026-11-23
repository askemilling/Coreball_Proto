"""Create a tiny, texture-free floating crystal GLB for Coreball."""
import bpy
import math
import mathutils
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "coreball-floating-crystal.glb"
PREVIEW = ROOT / "assets" / "coreball-floating-crystal-preview.png"
bpy.ops.wm.read_factory_settings(use_empty=True)

def material(name, color, emission=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = 0.08
    bsdf.inputs["Roughness"].default_value = 0.18
    bsdf.inputs["Transmission Weight"].default_value = 0.12
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*color, 1)
        bsdf.inputs["Emission Strength"].default_value = emission
    return mat

FACETS = [
    material("Coreball Sapphire", (0.035, 0.20, 0.95), 0.05),
    material("Coreball Cyan Facet", (0.06, 0.78, 1.0), 0.10),
    material("Coreball Deep Facet", (0.018, 0.035, 0.28), 0.0),
    material("Coreball Highlight", (0.62, 0.95, 1.0), 0.18),
]

def cut_gem(name, sides=8):
    """A single brilliant-cut sapphire: table, crown, girdle and pavilion."""
    rings = [(.31, .82), (.56, .48), (.58, .26), (.38, -.33)]
    vertices = [(0, 0, .93), (0, 0, -.86)]
    for radius, z in rings:
        for i in range(sides):
            angle = math.pi / 8 + math.tau * i / sides
            vertices.append((math.cos(angle) * radius, math.sin(angle) * radius, z))
    faces = []
    ring = lambda n, i: 2 + n * sides + i
    # Flat table and sharply partitioned crown create the polished game-gem look.
    faces.append(tuple(ring(0, i) for i in range(sides)))
    for band in range(3):
        for i in range(sides):
            a, b = ring(band, i), ring(band, (i + 1) % sides)
            c, d = ring(band + 1, (i + 1) % sides), ring(band + 1, i)
            faces.append((a, b, c, d))
    for i in range(sides):
        faces.append((ring(3, (i + 1) % sides), ring(3, i), 1))
    mesh = bpy.data.meshes.new(name + "Mesh")
    mesh.from_pydata(vertices, [], faces)
    for mat in FACETS:
        mesh.materials.append(mat)
    mesh.polygons[0].material_index = 3
    for index, poly in enumerate(mesh.polygons[1:], start=0):
        band, side = divmod(index, sides)
        poly.material_index = 3 if side in (0, 1) and band < 2 else (side + band) % 3
        poly.use_smooth = False
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj

# One separate, polished airborne gemstone: no cluster, pedestal or support.
cut_gem("CoreballFloatingSapphire")

bpy.context.scene.render.engine = "BLENDER_EEVEE"
bpy.context.scene.render.resolution_x = 512
bpy.context.scene.render.resolution_y = 512
bpy.context.scene.render.resolution_percentage = 100
bpy.context.scene.render.film_transparent = True

# Preview-only lighting and camera are excluded from the GLB export.
bpy.ops.object.light_add(type="AREA", location=(3, -4, 4))
key = bpy.context.object
key.data.energy = 800
key.data.shape = "DISK"
key.data.size = 4
bpy.ops.object.light_add(type="AREA", location=(-3, -1, 2))
bpy.context.object.data.energy = 450
bpy.context.object.data.color = (0.2, 0.65, 1.0)
bpy.ops.object.camera_add(location=(4.2, -6.2, 3.1))
camera = bpy.context.object
bpy.context.scene.camera = camera
direction = mathutils.Vector((0, 0, 0)) - camera.location
camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
bpy.context.scene.render.filepath = str(PREVIEW)
bpy.ops.render.render(write_still=True)

bpy.ops.object.select_all(action="DESELECT")
for obj in bpy.context.scene.objects:
    if obj.type == "MESH":
        obj.select_set(True)
bpy.context.view_layer.objects.active = bpy.data.objects["CoreballFloatingSapphire"]
bpy.ops.export_scene.gltf(
    filepath=str(OUT), export_format="GLB", use_selection=True,
    export_materials="EXPORT", export_apply=True, export_cameras=False,
    export_lights=False,
)
print(f"Wrote {OUT}")
