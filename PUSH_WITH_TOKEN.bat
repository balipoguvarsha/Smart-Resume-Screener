@echo off
color 0b
title Push to GitHub with Token - Smart Resume Screener
echo ====================================================================
echo               PUSH TO GITHUB (TOKEN AUTHENTICATION)
echo ====================================================================
echo.
echo GitHub no longer accepts normal account passwords for git push.
echo It requires a GitHub Personal Access Token (starts with ghp_...).
echo.
echo If you don't have a token yet, create one here in 10 seconds:
echo https://github.com/settings/tokens/new
echo (Check the 'repo' box and click 'Generate token')
echo.
echo ====================================================================
set /p GITHUB_TOKEN="Paste your GitHub Token (ghp_...): "

if "%GITHUB_TOKEN%"=="" (
    echo Error: No token entered.
    pause
    exit /b
)

echo.
echo Setting authenticated remote URL...
git remote remove origin 2>nul
git remote add origin https://balipoguvarsha:%GITHUB_TOKEN%@github.com/balipoguvarsha/Smart-Resume-Screener.git
git branch -M main

echo.
echo Pushing to GitHub repository...
git push -u origin main

echo.
echo ====================================================================
echo Resetting saved URL for security...
git remote set-url origin https://github.com/balipoguvarsha/Smart-Resume-Screener.git
echo.
echo Done! Check your GitHub page:
echo https://github.com/balipoguvarsha/Smart-Resume-Screener
echo ====================================================================
pause
