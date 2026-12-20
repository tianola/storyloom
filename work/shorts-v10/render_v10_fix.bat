@echo off
rem v10 fix re-render: L22 tempo shift from frame 2100, new end 2897
set STORYLOOM_PROFILE=lean
start "v10fix0" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v10\blender_scene_v10.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v10\frames" --range 2100:2498 --samples 16 > "G:\storyloom-v10\logs\fix0.log" 2>&1
start "v10fix1" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v10\blender_scene_v10.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v10\frames" --range 2499:2897 --samples 16 > "G:\storyloom-v10\logs\fix1.log" 2>&1
