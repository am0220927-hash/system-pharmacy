@echo off
chcp 65001 >nul
echo ========================================
echo تشغيل نظام إدارة الصيدليات
echo ========================================
echo.

REM التحقق من Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ خطأ: Python غير مثبت
    pause
    exit /b 1
)

REM التحقق من تثبيت المتطلبات
echo 🔍 التحقق من المتطلبات...
python -c "import flask" >nul 2>&1
if errorlevel 1 (
    echo 📦 تثبيت المتطلبات...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ❌ فشل تثبيت المتطلبات
        pause
        exit /b 1
    )
)

REM تشغيل التطبيق
echo 🚀 تشغيل التطبيق...
echo.
echo 📍 المتصفح سيفتح تلقائياً على: http://localhost:5000
echo.
echo ⚠️  اضغط Ctrl+C لإيقاف الخادم
echo.

python app.py

pause

