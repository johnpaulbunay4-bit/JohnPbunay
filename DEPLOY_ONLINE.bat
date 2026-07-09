@echo off
title Deploy AI Background Studio Online
color 0A
echo.
echo  =====================================================
echo   AI Background Studio - Free Online Deployment
echo  =====================================================
echo.
echo  This will publish your app to the internet FOR FREE
echo  using GitHub + Streamlit Cloud.
echo.
echo  You need:
echo   [1] Git installed  (https://git-scm.com/download/win)
echo   [2] A FREE GitHub account (https://github.com)
echo.
echo  No credit card. No token. Just a GitHub login.
echo  =====================================================
echo.
pause

:: Check git
git --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo  [ERROR] Git is not installed.
    echo  Download it from: https://git-scm.com/download/win
    echo  Then run this script again.
    echo.
    pause & exit /b 1
)

echo.
set /p GH_USER="  Enter your GitHub username: "
set /p REPO_NAME="  Enter a repo name (e.g. ai-bg-studio): "

echo.
echo  [1/4] Initializing git repo...
git init
git add .
git commit -m "Initial commit: AI Background Studio"

echo.
echo  [2/4] Creating GitHub repo and pushing...
echo  (A browser window will open - log in to GitHub if asked)
echo.

:: Use GitHub CLI if available, else manual instructions
gh --version >nul 2>&1
if not errorlevel 1 (
    gh repo create %REPO_NAME% --public --source=. --remote=origin --push
    goto deploy_step
)

:: Manual fallback
echo  GitHub CLI not found. Please do the following manually:
echo.
echo   1. Go to https://github.com/new
echo   2. Create a NEW PUBLIC repo named: %REPO_NAME%
echo   3. DO NOT add README or .gitignore
echo   4. Come back here and press any key
echo.
pause

git remote add origin https://github.com/%GH_USER%/%REPO_NAME%.git
git branch -M main
git push -u origin main

:deploy_step
echo.
echo  [3/4] Repo pushed to GitHub!
echo.
echo  [4/4] Now deploy on Streamlit Cloud (FREE, 1 minute):
echo.
echo   1. Open: https://share.streamlit.io
echo   2. Click "Sign in with GitHub"  (use same account)
echo   3. Click "New app"
echo   4. Select repo:  %GH_USER%/%REPO_NAME%
echo   5. Branch:       main
echo   6. Main file:    app.py
echo   7. Click "Deploy" - your app will be LIVE in ~2 min!
echo.
echo  Your app URL will be:
echo  https://%REPO_NAME%.streamlit.app
echo.

:: Open Streamlit Cloud in browser
start "" "https://share.streamlit.io"

echo.
echo  =====================================================
echo   Done! Follow the steps above in the browser.
echo  =====================================================
echo.
pause
