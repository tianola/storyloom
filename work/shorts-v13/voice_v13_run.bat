@echo off
cd /d F:\AI-PROJECTS\longform-explainer
set HF_HUB_OFFLINE=1
set TRANSFORMERS_OFFLINE=1
set PYTHONIOENCODING=utf-8
.venv\Scripts\python.exe work\shorts-v13\voice_v13.py > G:\storyloom-v13\logs\voice.log 2>&1
echo EXIT %ERRORLEVEL% >> G:\storyloom-v13\logs\voice.log
