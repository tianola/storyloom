@echo off
cd /d F:\AI-PROJECTS\longform-explainer
git push -u origin v15-voice-speed-reverb > G:\storyloom-v15\logs\push.log 2>&1
echo EXIT %ERRORLEVEL% >> G:\storyloom-v15\logs\push.log
