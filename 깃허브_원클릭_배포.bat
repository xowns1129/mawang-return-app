@echo off
chcp 65001 > nul
title 마왕족발 반품앱 GitHub Pages 원클릭 자동 배포기

echo ======================================================
echo    마왕족발 스마트 반품관제 앱 - GitHub Pages 자동 배포
echo ======================================================
echo.

cd /d "%~dp0"

echo [1/4] Git 상태를 확인하고 저장소를 초기화합니다...
if not exist ".git" (
    git init -b main
    git remote add origin https://github.com/xowns1129/mawang-return-app.git
)

echo [2/4] 모든 최신 웹앱 파일(index.html, manifest.json 등)을 스테이징합니다...
git add index.html manifest.json sw.js icon-192.png icon-512.png README.md 1_Code.gs.txt 2_Index.html.txt 설치가이드.html

echo [3/4] 최신 변경사항을 커밋합니다...
git commit -m "Update Mawang Return App v3.1: Standalone Web App with GAS API Bridge"

echo [4/4] GitHub(main 브랜치)로 배포 파일을 업로드합니다...
git push -u origin main

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ======================================================
    echo    🎉 GitHub 업로드가 성공적으로 완료되었습니다!
    echo.
    echo    * 웹앱 주소: https://xowns1129.github.io/mawang-return-app/
    echo    (처음 배포 시 GitHub 설정에서 Pages 활성화가 필요합니다)
    echo ======================================================
) else (
    echo.
    echo ⚠️ 푸시 중 오류가 발생했거나 로그인 인증이 필요할 수 있습니다.
)

echo.
pause
