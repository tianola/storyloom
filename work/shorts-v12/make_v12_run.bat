@echo off
cd /d F:\AI-PROJECTS\longform-explainer
python work\shorts-v12\make_v12.py --frames G:\storyloom-v12\frames > G:\storyloom-v12\make-full.log 2>&1
echo EXIT %ERRORLEVEL% >> G:\storyloom-v12\make-full.log
