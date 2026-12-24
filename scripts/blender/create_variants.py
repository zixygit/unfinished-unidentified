import bpy, os, mathutils
OUT = "C:/Users/CLICK/Desktop/project work/anti/assets/models"

def reset():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()

def tint_glb(src, dst, tint, name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=src)
    for mat in bpy.data.materials:
        if mat.use_nodes:
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                c = bsdf.inputs["Base Color"].default_value
                bsdf.inputs["Base Color"].default_value = (
                    min(1.0, c[0]*tint[0]), min(1.0, c[1]*tint[1]),
                    min(1.0, c[2]*tint[2]), c[3])
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, dst), export_format='GLB', use_selection=True)
    print("Exported", dst)

tint_glb(OUT+"/aldric.glb", "aldric_corrupted.glb", (0.6,1.4,0.6), "AldricCorrupted")
tint_glb(OUT+"/iron_executioner.glb", "iron_executioner_enraged.glb", (1.5,0.5,0.5), "IronExecutionerEnraged")
print("DONE")
