@echo off
title Push to GitHub - Smart Resume Screener
echo ========================================================
echo         Pushing Project to GitHub Repository
echo ========================================================
echo.
echo Target Repository: https://github.com/balipoguvarsha/Smart-Resume-Screener.git
echo.

git branch -M main
git push -u origin main

echo.
echo ========================================================
echo   Done! Check your repository:
echo   https://github.com/balipoguvarsha/Smart-Resume-Screener
echo ========================================================
pause
