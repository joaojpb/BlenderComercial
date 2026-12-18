"""Save the approved Bordeaux product scene for high-resolution evaluation."""
import bpy
import sys
from pathlib import Path

destination = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
assert not destination.exists(), destination
scene = bpy.context.scene
assert scene.camera.data.lens == 100
scene.render.engine = "CYCLES"
scene.render.resolution_x = 3000
scene.render.resolution_y = 4500
scene.render.resolution_percentage = 100
scene.render.use_border = False
scene.render.use_crop_to_border = False
scene.cycles.samples = 192
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = .01
scene.cycles.use_denoising = True
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = "//../renders/019_bordeaux_final.png"
scene["Project stage"] = "Bordeaux red wine — approved reference for evaluation"
scene["Final evaluation settings"] = "3000 × 4500, 192 samples, 100 mm lens"
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(destination), relative_remap=False)
