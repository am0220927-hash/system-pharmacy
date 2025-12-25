# سكريبت PowerShell لبناء الملف التنفيذي
# نظام إدارة الصيدليات

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "بناء ملف تنفيذي لنظام إدارة الصيدليات" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# التحقق من Python
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Python مثبت: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ خطأ: Python غير مثبت أو غير موجود في PATH" -ForegroundColor Red
    Read-Host "اضغط Enter للخروج"
    exit 1
}

# التحقق من PyInstaller
Write-Host "🔍 التحقق من PyInstaller..." -ForegroundColor Yellow
try {
    python -c "import PyInstaller" 2>&1 | Out-Null
    Write-Host "✅ PyInstaller مثبت" -ForegroundColor Green
} catch {
    Write-Host "📦 تثبيت PyInstaller..." -ForegroundColor Yellow
    pip install pyinstaller==6.3.0
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ فشل تثبيت PyInstaller" -ForegroundColor Red
        Read-Host "اضغط Enter للخروج"
        exit 1
    }
}

# التحقق من jaraco و platformdirs
Write-Host "🔍 التحقق من jaraco و platformdirs..." -ForegroundColor Yellow
try {
    python -c "import jaraco; import platformdirs" 2>&1 | Out-Null
    Write-Host "✅ jaraco و platformdirs مثبتان" -ForegroundColor Green
} catch {
    Write-Host "📦 تثبيت jaraco و platformdirs والتبعيات..." -ForegroundColor Yellow
    pip install jaraco.classes jaraco.text jaraco.functools setuptools platformdirs
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ فشل تثبيت الحزم المطلوبة" -ForegroundColor Red
        Read-Host "اضغط Enter للخروج"
        exit 1
    }
}

# تنظيف المجلدات السابقة
Write-Host "🧹 تنظيف المجلدات السابقة..." -ForegroundColor Yellow
if (Test-Path "build") { Remove-Item -Recurse -Force "build" }
if (Test-Path "dist") { Remove-Item -Recurse -Force "dist" }
if (Test-Path "__pycache__") { Remove-Item -Recurse -Force "__pycache__" }
Get-ChildItem -Filter "*.spec" | Remove-Item -Force

# بناء الملف التنفيذي
Write-Host "🔨 بدء بناء الملف التنفيذي..." -ForegroundColor Yellow
Write-Host "هذا قد يستغرق بضع دقائق..." -ForegroundColor Yellow
Write-Host ""

$buildCommand = @(
    "pyinstaller",
    "--name=PharmacyManagementSystem",
    "--onefile",
    "--windowed",
    "--add-data=`"templates;templates`"",
    "--add-data=`"static;static`"",
    "--hidden-import=flask",
    "--hidden-import=flask_sqlalchemy",
    "--hidden-import=flask_login",
    "--hidden-import=werkzeug.security",
    "--hidden-import=sqlalchemy",
    "--hidden-import=schedule",
    "--hidden-import=threading",
    "--hidden-import=pkg_resources",
    "--hidden-import=jaraco",
    "--hidden-import=jaraco.classes",
    "--hidden-import=jaraco.text",
    "--hidden-import=jaraco.functools",
    "--hidden-import=setuptools",
    "--hidden-import=platformdirs",
    "--collect-all=flask",
    "--collect-all=werkzeug",
    "--collect-all=jinja2",
    "--collect-all=pkg_resources",
    "--noconsole",
    "--clean",
    "app.py"
)

& python -m PyInstaller $buildCommand

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "❌ فشل بناء الملف التنفيذي" -ForegroundColor Red
    Read-Host "اضغط Enter للخروج"
    exit 1
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "✅ تم بناء الملف التنفيذي بنجاح!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "📁 الملف موجود في: dist\PharmacyManagementSystem.exe" -ForegroundColor Cyan
Write-Host ""
Write-Host "💡 يمكنك الآن تشغيل الملف التنفيذي مباشرة" -ForegroundColor Yellow
Write-Host ""
Read-Host "اضغط Enter للخروج"

