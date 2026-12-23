@echo off
cd /d F:\AI-PROJECTS\longform-explainer
set STORYLOOM_PROFILE=lean
set PYTHONIOENCODING=utf-8
start /min /wait cmd /c "tools\blender-4.5.15-windows-x64\blender.exe -b --factory-startup -noaudio --python work\shorts-v13\blender_scene_v13.py -- --human-dir F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d --range 204:297 --out G:\storyloom-v13\frames > G:\storyloom-v13\logs\rerender-a.log 2>&1"
start /min /wait cmd /c "tools\blender-4.5.15-windows-x64\blender.exe -b --factory-startup -noaudio --python work\shorts-v13\blender_scene_v13.py -- --human-dir F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d --range 435:493 --out G:\storyloom-v13\frames > G:\storyloom-v13\logs\rerender-b.log 2>&1"
echo RERENDER_DONE > G:\storyloom-v13\logs\rerender-done.log
