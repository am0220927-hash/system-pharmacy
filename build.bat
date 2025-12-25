@echo off
chcp 65001 >nul
echo ========================================
echo بناء ملف تنفيذي لنظام إدارة الصيدليات
echo ========================================
echo.

REM التحقق من تثبيت Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ خطأ: Python غير مثبت أو غير موجود في PATH
    pause
    exit /b 1
)

REM التحقق من تثبيت PyInstaller
echo 🔍 التحقق من PyInstaller...
python -c "import PyInstaller" >nul 2>&1
if errorlevel 1 (
    echo 📦 تثبيت PyInstaller...
    pip install pyinstaller==6.3.0
    if errorlevel 1 (
        echo ❌ فشل تثبيت PyInstaller
        pause
        exit /b 1
    )
)

REM التحقق من تثبيت jaraco و platformdirs
echo 🔍 التحقق من jaraco و platformdirs...
python -c "import jaraco; import platformdirs" >nul 2>&1
if errorlevel 1 (
    echo 📦 تثبيت jaraco و platformdirs والتبعيات...
    pip install jaraco.classes jaraco.text jaraco.functools setuptools platformdirs
    if errorlevel 1 (
        echo ❌ فشل تثبيت الحزم المطلوبة
        pause
        exit /b 1
    )
)

REM إغلاق الملف التنفيذي إذا كان مفتوحاً
echo 🔒 التحقق من الملف التنفيذي...
taskkill /F /IM PharmacyManagementSystem.exe >nul 2>&1
timeout /t 2 /nobreak >nul

REM تنظيف المجلدات السابقة
echo 🧹 تنظيف المجلدات السابقة...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist __pycache__ rmdir /s /q __pycache__
if exist *.spec del /q *.spec

REM محاولة حذف الملف التنفيذي إذا كان موجوداً
if exist "dist\PharmacyManagementSystem.exe" (
    echo 🗑️  حذف الملف التنفيذي القديم...
    del /f /q "dist\PharmacyManagementSystem.exe" >nul 2>&1
    timeout /t 1 /nobreak >nul
)

REM بناء الملف التنفيذي
echo 🔨 بدء بناء الملف التنفيذي...
echo هذا قد يستغرق بضع دقائق...
echo.

pyinstaller --name=PharmacyManagementSystem --onefile --windowed --add-data="templates;templates" --add-data="static;static" --hidden-import=flask --hidden-import=flask_sqlalchemy --hidden-import=flask_login --hidden-import=werkzeug.security --hidden-import=sqlalchemy --hidden-import=schedule --hidden-import=threading --hidden-import=re --hidden-import=json --hidden-import=dateutil --hidden-import=pkg_resources --hidden-import=jaraco --hidden-import=jaraco.classes --hidden-import=jaraco.text --hidden-import=jaraco.functools --hidden-import=setuptools --hidden-import=platformdirs --collect-all=flask --collect-all=werkzeug --collect-all=jinja2 --collect-all=pkg_resources --noconsole --clean app.py

if errorlevel 1 (
    echo ❌ فشل بناء الملف التنفيذي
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
echo 💡 يمكنك الآن تشغيل الملف التنفيذي مباشرة
echo.
pause

