@echo off
rem Storyloom v14 Wi-Fi render: Blender 4.5.15 lean TAA8, 4 chunks.
rem Audit-defect repair only; script/voice/timing protected
rem protected (106.343s, 3190 frames, new frame dir).
set STORYLOOM_PROFILE=lean
if not exist "G:\storyloom-v14\frames" mkdir "G:\storyloom-v14\frames"
if not exist "G:\storyloom-v14\logs" mkdir "G:\storyloom-v14\logs"
start "v14chunk0" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v14\blender_scene_v14.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v14\frames" --range 1:798 --samples 16 > "G:\storyloom-v14\logs\chunk0.log" 2>&1
start "v14chunk1" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v14\blender_scene_v14.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v14\frames" --range 799:1595 --samples 16 > "G:\storyloom-v14\logs\chunk1.log" 2>&1
start "v14chunk2" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v14\blender_scene_v14.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v14\frames" --range 1596:2392 --samples 16 > "G:\storyloom-v14\logs\chunk2.log" 2>&1
start "v14chunk3" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v14\blender_scene_v14.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v14\frames" --range 2393:3190 --samples 16 > "G:\storyloom-v14\logs\chunk3.log" 2>&1
