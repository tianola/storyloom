@echo off
cd /d F:\AI-PROJECTS\longform-explainer
set STORYLOOM_PROFILE=lean
for %%R in (1:82 1924:2062) do (
  tools\blender-4.5.15-windows-x64\blender.exe -b --factory-startup -noaudio --python work\shorts-v15\blender_scene_v15.py -- --human-dir F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d --out G:\storyloom-v15\frames --range %%R --samples 16 >> G:\storyloom-v15\logs\rerender2.log 2>&1
)
echo RERENDER2_DONE >> G:\storyloom-v15\logs\rerender2.log
