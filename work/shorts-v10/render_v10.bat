@echo off
rem Storyloom v10 Wi-Fi render: Blender 4.5.15 lean TAA8, 4 chunks.
rem Same scene/profile as v9; only voice/timing changed (97.079s,
rem 2912 frames). Anchor drift vs v9 up to 16.6s, so full re-render.
set STORYLOOM_PROFILE=lean
if not exist "G:\storyloom-v10\frames" mkdir "G:\storyloom-v10\frames"
if not exist "G:\storyloom-v10\logs" mkdir "G:\storyloom-v10\logs"
start "v10chunk0" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v10\blender_scene_v10.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v10\frames" --range 1:728 --samples 16 > "G:\storyloom-v10\logs\chunk0.log" 2>&1
start "v10chunk1" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v10\blender_scene_v10.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v10\frames" --range 729:1456 --samples 16 > "G:\storyloom-v10\logs\chunk1.log" 2>&1
start "v10chunk2" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v10\blender_scene_v10.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v10\frames" --range 1457:2184 --samples 16 > "G:\storyloom-v10\logs\chunk2.log" 2>&1
start "v10chunk3" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v10\blender_scene_v10.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v10\frames" --range 2185:2912 --samples 16 > "G:\storyloom-v10\logs\chunk3.log" 2>&1
