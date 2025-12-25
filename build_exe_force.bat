@echo off
chcp 65001 >nul
echo ========================================
echo بناء ملف تنفيذي - إجبار الإغلاق
echo ========================================
echo.

REM إغلاق جميع عمليات الملف التنفيذي
echo 🔒 إغلاق جميع عمليات الملف التنفيذي...
taskkill /F /IM PharmacyManagementSystem.exe >nul 2>&1
timeout /t 3 /nobreak >nul

REM إعادة تسمية الملف القديم بدلاً من حذفه
if exist "dist\PharmacyManagementSystem.exe" (
    echo 🔄 إعادة تسمية الملف القديم...
    ren "dist\PharmacyManagementSystem.exe" "PharmacyManagementSystem.exe.old" >nul 2>&1
    timeout /t 2 /nobreak >nul
)

REM حذف الملف القديم إذا كان موجوداً
if exist "dist\PharmacyManagementSystem.exe.old" (
    del /f /q "dist\PharmacyManagementSystem.exe.old" >nul 2>&1
)

REM تنظيف المجلدات
echo 🧹 تنظيف المجلدات...
if exist build rmdir /s /q build
if exist __pycache__ rmdir /s /q __pycache__

REM البناء
echo 🔨 بدء البناء...
pyinstaller --name=PharmacyManagementSystem --onefile --windowed --add-data="templates;templates" --add-data="static;static" --hidden-import=flask --hidden-import=flask_sqlalchemy --hidden-import=flask_login --hidden-import=werkzeug.security --hidden-import=sqlalchemy --hidden-import=schedule --hidden-import=threading --hidden-import=re --hidden-import=json --hidden-import=dateutil --hidden-import=pkg_resources --hidden-import=jaraco --hidden-import=jaraco.classes --hidden-import=jaraco.text --hidden-import=jaraco.functools --hidden-import=setuptools --hidden-import=platformdirs --collect-all=flask --collect-all=werkzeug --collect-all=jinja2 --collect-all=pkg_resources --noconsole --clean app.py

if errorlevel 1 (
    echo ❌ فشل البناء
    pause
    exit /b 1
)

echo.
echo ========================================
echo ✅ تم بناء الملف التنفيذي بنجاح!
echo ========================================
echo.
echo 📁 الملف موجود في: dist\PharmacyManagementSystem.exe
echo.
pause

