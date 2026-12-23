@echo off
cd /d F:\AI-PROJECTS\longform-explainer
git push -u origin v14-audio-animation > G:\storyloom-v14\logs\push.log 2>&1
echo EXIT %ERRORLEVEL% >> G:\storyloom-v14\logs\push.log
