@echo off
color 0b
title Push to GitHub - Smart Resume Screener
echo ====================================================================
echo               PUSHING CODE TO GITHUB REPOSITORY
echo ====================================================================
echo.
echo Target URL: https://github.com/balipoguvarsha/Smart-Resume-Screener.git
echo.
echo [1/3] Adding files and setting branch to main...
git branch -M main
git remote remove origin 2>nul
git remote add origin https://github.com/balipoguvarsha/Smart-Resume-Screener.git

echo.
echo [2/3] Pushing to GitHub...
echo (If a browser window or popup opens asking you to Sign in, please click Sign in/Authorize)
echo.
git push -u origin main

echo.
echo ====================================================================
echo [3/3] Done! Check your GitHub repository in your browser:
echo https://github.com/balipoguvarsha/Smart-Resume-Screener
echo ====================================================================
echo.
pause
