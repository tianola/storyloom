@echo off
rem Storyloom v7 Wi-Fi render: Blender 4.5.15 lean TAA8, 4 chunks.
rem 5.3.1 A/B failed scene build (human3d Action.fcurves removed);
rem see docs/V7-LICENSE-LEDGER.md / v7 report. Frames on G: (F: full).
set STORYLOOM_PROFILE=lean
if not exist "G:\storyloom-v7\frames" mkdir "G:\storyloom-v7\frames"
if not exist "G:\storyloom-v7\logs" mkdir "G:\storyloom-v7\logs"
start "v7chunk0" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v7\blender_scene_v7.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v7\frames" --range 1:600 --samples 16 > "G:\storyloom-v7\logs\chunk0.log" 2>&1
start "v7chunk1" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v7\blender_scene_v7.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v7\frames" --range 601:1200 --samples 16 > "G:\storyloom-v7\logs\chunk1.log" 2>&1
start "v7chunk2" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v7\blender_scene_v7.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v7\frames" --range 1201:1800 --samples 16 > "G:\storyloom-v7\logs\chunk2.log" 2>&1
start "v7chunk3" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v7\blender_scene_v7.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v7\frames" --range 1801:2397 --samples 16 > "G:\storyloom-v7\logs\chunk3.log" 2>&1
