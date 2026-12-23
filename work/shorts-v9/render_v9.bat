@echo off
rem Storyloom v9 Wi-Fi render: Blender 4.5.15 lean TAA8, 4 chunks.
rem Same profile as v8 (STORYLOOM_PROFILE=lean, verified PROFILE_JSON).
set STORYLOOM_PROFILE=lean
if not exist "G:\storyloom-v9\frames" mkdir "G:\storyloom-v9\frames"
if not exist "G:\storyloom-v9\logs" mkdir "G:\storyloom-v9\logs"
start "v9chunk0" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v9\blender_scene_v9.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v9\frames" --range 1:600 --samples 16 > "G:\storyloom-v9\logs\chunk0.log" 2>&1
start "v9chunk1" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v9\blender_scene_v9.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v9\frames" --range 601:1200 --samples 16 > "G:\storyloom-v9\logs\chunk1.log" 2>&1
start "v9chunk2" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v9\blender_scene_v9.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v9\frames" --range 1201:1800 --samples 16 > "G:\storyloom-v9\logs\chunk2.log" 2>&1
start "v9chunk3" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v9\blender_scene_v9.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v9\frames" --range 1801:2406 --samples 16 > "G:\storyloom-v9\logs\chunk3.log" 2>&1
