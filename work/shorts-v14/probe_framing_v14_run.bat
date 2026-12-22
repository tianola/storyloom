@echo off
cd /d F:\AI-PROJECTS\longform-explainer
set STORYLOOM_PROFILE=lean
set PYTHONIOENCODING=utf-8
tools\blender-4.5.15-windows-x64\blender.exe -b --factory-startup -noaudio --python work\shorts-v14\blender_scene_v14.py -- --human-dir F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d --probe-framing > G:\storyloom-v14\logs\framing-probe.log 2>&1
echo EXIT %ERRORLEVEL% >> G:\storyloom-v14\logs\framing-probe.log
.venv\Scripts\python.exe -c "import pathlib,json; lines=pathlib.Path(r'G:\storyloom-v14\logs\framing-probe.log').read_text(encoding='utf-8',errors='replace').splitlines(); row=[l for l in lines if l.startswith('FRAMING_JSON ')][-1]; data=json.loads(row[len('FRAMING_JSON '):]); pathlib.Path(r'work\shorts-v14\framing-probe.json').write_text(json.dumps(data,indent=1),encoding='utf-8'); print('framing rows',len(data))" >> G:\storyloom-v14\logs\framing-probe.log 2>&1
echo EXTRACT_EXIT %ERRORLEVEL% >> G:\storyloom-v14\logs\framing-probe.log
