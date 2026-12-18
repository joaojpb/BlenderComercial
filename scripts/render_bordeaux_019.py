"""Render the saved evaluation scene, optionally as a lightweight preview."""
import bpy
import sys
from pathlib import Path

args = sys.argv[sys.argv.index("--") + 1:]
scene = bpy.context.scene
if "--test" in args:
    scene.render.resolution_x = 480
    scene.render.resolution_y = 720
    scene.cycles.samples = 16
preferences = bpy.context.preferences.addons["cycles"].preferences
try:
    preferences.compute_device_type = "OPTIX"
    preferences.get_devices()
    gpu = any(device.type == "OPTIX" for device in preferences.devices)
    for device in preferences.devices:
        device.use = device.type == "OPTIX"
except Exception:
    gpu = False
scene.cycles.device = "GPU" if gpu else "CPU"
scene.render.filepath = str(Path(args[0]).resolve())
bpy.ops.render.render(write_still=True)
