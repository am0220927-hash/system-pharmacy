@echo off
chcp 65001 >nul
echo ========================================
echo بناء ملف تنفيذي - طريقة آمنة
echo ========================================
echo.

REM إغلاق جميع عمليات الملف التنفيذي
echo 🔒 إغلاق جميع عمليات الملف التنفيذي...
taskkill /F /IM PharmacyManagementSystem.exe >nul 2>&1
timeout /t 3 /nobreak >nul

REM استخدام اسم مؤقت للبناء
set TEMP_EXE_NAME=PharmacyManagementSystem_temp.exe

REM تنظيف المجلدات
echo 🧹 تنظيف المجلدات...
if exist build rmdir /s /q build
if exist __pycache__ rmdir /s /q __pycache__

REM البناء باسم مؤقت
echo 🔨 بدء البناء باسم مؤقت...
pyinstaller --name=%TEMP_EXE_NAME% --onefile --windowed --add-data="templates;templates" --add-data="static;static" --hidden-import=flask --hidden-import=flask_sqlalchemy --hidden-import=flask_login --hidden-import=werkzeug.security --hidden-import=sqlalchemy --hidden-import=schedule --hidden-import=threading --hidden-import=re --hidden-import=json --hidden-import=dateutil --hidden-import=pkg_resources --hidden-import=jaraco --hidden-import=jaraco.classes --hidden-import=jaraco.text --hidden-import=jaraco.functools --hidden-import=setuptools --hidden-import=platformdirs --collect-all=flask --collect-all=werkzeug --collect-all=jinja2 --collect-all=pkg_resources --noconsole --clean app.py

if errorlevel 1 (
    echo ❌ فشل البناء
    pause
    exit /b 1
)

REM الانتظار قليلاً
timeout /t 2 /nobreak >nul

REM حذف الملف القديم إذا كان موجوداً
if exist "dist\PharmacyManagementSystem.exe" (
    echo 🗑️  حذف الملف القديم...
    del /f /q "dist\PharmacyManagementSystem.exe" >nul 2>&1
    timeout /t 2 /nobreak >nul
)

REM إعادة تسمية الملف المؤقت
if exist "dist\%TEMP_EXE_NAME%" (
    echo 🔄 إعادة تسمية الملف...
    ren "dist\%TEMP_EXE_NAME%" "PharmacyManagementSystem.exe" >nul 2>&1
    if errorlevel 1 (
        echo ⚠️  فشل إعادة التسمية، الملف موجود باسم: %TEMP_EXE_NAME%
    ) else (
        echo ✅ تم إعادة التسمية بنجاح
    )
)

echo.
echo ========================================
echo ✅ تم بناء الملف التنفيذي بنجاح!
echo ========================================
echo.
if exist "dist\PharmacyManagementSystem.exe" (
    echo 📁 الملف موجود في: dist\PharmacyManagementSystem.exe
) else if exist "dist\%TEMP_EXE_NAME%" (
    echo 📁 الملف موجود في: dist\%TEMP_EXE_NAME%
    echo ⚠️  يرجى إعادة تسميته يدوياً إلى PharmacyManagementSystem.exe
)
echo.
pause

