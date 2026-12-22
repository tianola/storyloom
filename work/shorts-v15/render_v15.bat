@echo off
rem Storyloom v15 Wi-Fi render: Blender 4.5.15 lean TAA8, 4 chunks.
rem Only narration speed +20% and voice reverb -30% vs v14
rem (88.569s, 2657 frames, new frame dir).
set STORYLOOM_PROFILE=lean
if not exist "G:\storyloom-v15\frames" mkdir "G:\storyloom-v15\frames"
if not exist "G:\storyloom-v15\logs" mkdir "G:\storyloom-v15\logs"
start "v15chunk0" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v15\blender_scene_v15.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v15\frames" --range 1:665 --samples 16 > "G:\storyloom-v15\logs\chunk0.log" 2>&1
start "v15chunk1" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v15\blender_scene_v15.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v15\frames" --range 666:1329 --samples 16 > "G:\storyloom-v15\logs\chunk1.log" 2>&1
start "v15chunk2" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v15\blender_scene_v15.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v15\frames" --range 1330:1993 --samples 16 > "G:\storyloom-v15\logs\chunk2.log" 2>&1
start "v15chunk3" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --factory-startup -noaudio --python "F:\AI-PROJECTS\longform-explainer\work\shorts-v15\blender_scene_v15.py" -- --human-dir "F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d" --out "G:\storyloom-v15\frames" --range 1994:2657 --samples 16 > "G:\storyloom-v15\logs\chunk3.log" 2>&1
