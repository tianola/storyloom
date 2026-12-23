@echo off
rem Storyloom v11 Wi-Fi render: Blender 4.5.15 lean TAA8, 4 chunks.
rem Same scene/profile as v10; only voice/timing changed
rem (Kokoro am_michael natural, 115.2s, 3456 frames).
set STORYLOOM_PROFILE=lean
if not exist "G:\storyloom-v11\frames" mkdir "G:\storyloom-v11\frames"
if not exist "G:\storyloom-v11\logs" mkdir "G:\storyloom-v11\logs"
start "v11chunk0" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v11\blender_scene_v11.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v11\frames" --range 1:864 --samples 16 > "G:\storyloom-v11\logs\chunk0.log" 2>&1
start "v11chunk1" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v11\blender_scene_v11.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v11\frames" --range 865:1728 --samples 16 > "G:\storyloom-v11\logs\chunk1.log" 2>&1
start "v11chunk2" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v11\blender_scene_v11.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v11\frames" --range 1729:2592 --samples 16 > "G:\storyloom-v11\logs\chunk2.log" 2>&1
start "v11chunk3" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v11\blender_scene_v11.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v11\frames" --range 2593:3456 --samples 16 > "G:\storyloom-v11\logs\chunk3.log" 2>&1
