@echo off
rem Storyloom v12 Wi-Fi render: Blender 4.5.15 lean TAA8, 4 chunks.
rem Same profile/voice/timing as v11; only character acting +
rem analytic signal field changed (115.2s, 3456 frames).
set STORYLOOM_PROFILE=lean
if not exist "G:\storyloom-v12\frames" mkdir "G:\storyloom-v12\frames"
if not exist "G:\storyloom-v12\logs" mkdir "G:\storyloom-v12\logs"
start "v12chunk0" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v12\blender_scene_v12.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v12\frames" --range 1:864 --samples 16 > "G:\storyloom-v12\logs\chunk0.log" 2>&1
start "v12chunk1" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v12\blender_scene_v12.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v12\frames" --range 865:1728 --samples 16 > "G:\storyloom-v12\logs\chunk1.log" 2>&1
start "v12chunk2" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v12\blender_scene_v12.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v12\frames" --range 1729:2592 --samples 16 > "G:\storyloom-v12\logs\chunk2.log" 2>&1
start "v12chunk3" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v12\blender_scene_v12.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v12\frames" --range 2593:3456 --samples 16 > "G:\storyloom-v12\logs\chunk3.log" 2>&1
