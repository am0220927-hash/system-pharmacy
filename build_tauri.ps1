# سكريبت PowerShell لبناء تطبيق Tauri
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "بناء تطبيق Tauri لنظام إدارة الصيدليات" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# التحقق من Node.js
try {
    $nodeVersion = node --version 2>&1
    Write-Host "✅ Node.js: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ خطأ: Node.js غير مثبت" -ForegroundColor Red
    Write-Host "يرجى تثبيت Node.js من https://nodejs.org" -ForegroundColor Yellow
    Read-Host "اضغط Enter للخروج"
    exit 1
}

# التحقق من Rust
try {
    $rustVersion = rustc --version 2>&1
    Write-Host "✅ Rust: $rustVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ خطأ: Rust غير مثبت" -ForegroundColor Red
    Write-Host "يرجى تثبيت Rust من https://rustup.rs" -ForegroundColor Yellow
    Read-Host "اضغط Enter للخروج"
    exit 1
}

# التحقق من Python
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Python: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ خطأ: Python غير مثبت" -ForegroundColor Red
    Read-Host "اضغط Enter للخروج"
    exit 1
}

# تثبيت npm dependencies
if (-not (Test-Path "node_modules")) {
    Write-Host "📦 تثبيت npm dependencies..." -ForegroundColor Yellow
    npm install
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ فشل تثبيت npm dependencies" -ForegroundColor Red
        Read-Host "اضغط Enter للخروج"
        exit 1
    }
}

# بناء التطبيق
Write-Host "🔨 بدء بناء التطبيق..." -ForegroundColor Yellow
Write-Host "هذا قد يستغرق بضع دقائق..." -ForegroundColor Yellow
Write-Host ""

npm run build

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ فشل بناء التطبيق" -ForegroundColor Red
    Read-Host "اضغط Enter للخروج"
    exit 1
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "✅ تم بناء التطبيق بنجاح!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "📁 الملف موجود في: src-tauri\target\release\" -ForegroundColor Cyan
Write-Host ""
Read-Host "اضغط Enter للخروج"

