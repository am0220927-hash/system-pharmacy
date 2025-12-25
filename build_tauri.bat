@echo off
chcp 65001 >nul
echo ========================================
echo بناء تطبيق Tauri لنظام إدارة الصيدليات
echo ========================================
echo.

REM التحقق من Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ خطأ: Node.js غير مثبت
    echo يرجى تثبيت Node.js من https://nodejs.org
    pause
    exit /b 1
)

REM التحقق من Rust
rustc --version >nul 2>&1
if errorlevel 1 (
    echo ❌ خطأ: Rust غير مثبت
    echo يرجى تثبيت Rust من https://rustup.rs
    pause
    exit /b 1
)

REM التحقق من Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ خطأ: Python غير مثبت
    pause
    exit /b 1
)

REM تثبيت npm dependencies
echo 📦 تثبيت npm dependencies...
call npm install
if errorlevel 1 (
    echo ❌ فشل تثبيت npm dependencies
    pause
    exit /b 1
)

REM بناء التطبيق
echo 🔨 بدء بناء التطبيق...
echo هذا قد يستغرق بضع دقائق...
echo.

call npm run build

if errorlevel 1 (
    echo ❌ فشل بناء التطبيق
    pause
    exit /b 1
)

echo.
echo ========================================
echo ✅ تم بناء التطبيق بنجاح!
echo ========================================
echo.
echo 📁 الملف موجود في: src-tauri\target\release\
echo.
pause

