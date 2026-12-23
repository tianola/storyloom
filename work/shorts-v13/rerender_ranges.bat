@echo off
cd /d F:\AI-PROJECTS\longform-explainer
set STORYLOOM_PROFILE=lean
for %%R in (1:82 506:661 1441:1524 1756:2382) do (
  tools\blender-4.5.15-windows-x64\blender.exe -b --factory-startup -noaudio --python work\shorts-v13\blender_scene_v13.py -- --human-dir F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d --out G:\storyloom-v13\frames --range %%R --samples 16 >> G:\storyloom-v13\logs\rerender.log 2>&1
)
echo RERENDER_DONE >> G:\storyloom-v13\logs\rerender.log
