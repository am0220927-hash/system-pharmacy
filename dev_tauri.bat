@echo off
chcp 65001 >nul
echo ========================================
echo تشغيل تطبيق Tauri في وضع التطوير
echo ========================================
echo.

REM التحقق من Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ خطأ: Node.js غير مثبت
    pause
    exit /b 1
)

REM التحقق من Rust
rustc --version >nul 2>&1
if errorlevel 1 (
    echo ❌ خطأ: Rust غير مثبت
    pause
    exit /b 1
)

REM تثبيت npm dependencies إذا لم تكن مثبتة
if not exist "node_modules" (
    echo 📦 تثبيت npm dependencies...
    call npm install
)

REM تشغيل في وضع التطوير
echo 🚀 تشغيل التطبيق في وضع التطوير...
echo.
call npm run dev

