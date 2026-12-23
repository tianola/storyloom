@echo off
cd /d F:\AI-PROJECTS\longform-explainer
git push -u origin v13-script-hook > G:\storyloom-v13\logs\push.log 2>&1
echo EXIT %ERRORLEVEL% >> G:\storyloom-v13\logs\push.log
