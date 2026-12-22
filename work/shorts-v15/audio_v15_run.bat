@echo off
cd /d F:\AI-PROJECTS\longform-explainer
set HF_HUB_OFFLINE=1
set TRANSFORMERS_OFFLINE=1
set PYTHONIOENCODING=utf-8
.venv\Scripts\python.exe work\shorts-v15\make_v15.py --audio-only > G:\storyloom-v15\logs\audio.log 2>&1
echo EXIT %ERRORLEVEL% >> G:\storyloom-v15\logs\audio.log
