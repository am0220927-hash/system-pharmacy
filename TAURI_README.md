# 🚀 بناء تطبيق Tauri لنظام إدارة الصيدليات

## 📋 المتطلبات

### 1. Node.js و npm
- تحميل من: https://nodejs.org
- الإصدار المطلوب: 16.x أو أحدث

### 2. Rust
- تحميل من: https://rustup.rs
- أو تشغيل:
  ```bash
  curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
  ```

### 3. Python
- Python 3.7 أو أحدث
- جميع المكتبات المطلوبة (من requirements.txt)

### 4. أدوات البناء (Windows)
- Microsoft Visual C++ Build Tools
- أو Visual Studio مع C++ workload

## 🛠️ التثبيت

### الخطوة 1: تثبيت المتطلبات
```bash
# تثبيت npm dependencies
npm install

# تثبيت Python dependencies
pip install -r requirements.txt
```

### الخطوة 2: التحقق من التثبيت
```bash
# التحقق من Node.js
node --version

# التحقق من Rust
rustc --version

# التحقق من Python
python --version
```

## 🚀 التشغيل

### وضع التطوير:
```bash
# Windows
dev_tauri.bat

# أو مباشرة
npm run dev
```

### البناء للإنتاج:
```bash
# Windows
build_tauri.bat

# أو مباشرة
npm run build
```

## 📦 البناء لأنظمة مختلفة

### Windows:
```bash
npm run build:windows
```

### Linux:
```bash
npm run build:linux
```

### macOS:
```bash
npm run build:macos
```

## 📁 هيكل المشروع

```
pharmacy-management-system/
├── src-tauri/          # Rust backend
│   ├── src/
│   │   └── main.rs     # Rust main file
│   ├── Cargo.toml      # Rust dependencies
│   └── build.rs        # Build script
├── templates/          # Flask templates
├── static/             # Static files
├── app.py              # Flask application
├── tauri.conf.json     # Tauri configuration
├── package.json        # Node.js dependencies
└── build_tauri.bat     # Build script
```

## 🎯 المميزات

- ✅ **حجم أصغر**: ملفات أصغر من PyInstaller
- ✅ **أداء أفضل**: Rust backend سريع
- ✅ **أمان أعلى**: Tauri أكثر أماناً
- ✅ **دعم متعدد المنصات**: Windows, Linux, macOS
- ✅ **واجهة حديثة**: استخدام web technologies

## 🔧 الإعدادات

### تغيير العنوان:
عدّل في `tauri.conf.json`:
```json
"windows": [{
  "title": "عنوانك هنا"
}]
```

### تغيير الأيقونة:
ضع ملفات الأيقونات في `src-tauri/icons/`:
- `32x32.png`
- `128x128.png`
- `128x128@2x.png`
- `icon.icns` (macOS)
- `icon.ico` (Windows)

## 🐛 حل المشاكل

### المشكلة: "Rust not found"
**الحل**: تثبيت Rust من https://rustup.rs

### المشكلة: "Node.js not found"
**الحل**: تثبيت Node.js من https://nodejs.org

### المشكلة: "Failed to compile"
**الحل**: 
```bash
# تحديث Rust
rustup update

# تنظيف البناء
cd src-tauri
cargo clean
cd ..
npm run build
```

### المشكلة: "Flask server not starting"
**الحل**: تأكد من تثبيت جميع Python dependencies:
```bash
pip install -r requirements.txt
```

## 📝 ملاحظات

- التطبيق يستخدم Flask كـ backend و Tauri كـ frontend
- في وضع التطوير، Flask يعمل على `http://localhost:5000`
- في الإنتاج، Flask يُضمّن داخل التطبيق
- قاعدة البيانات تُنشأ في نفس مجلد التطبيق

## 🎉 بعد البناء

بعد البناء الناجح، ستجد:
- **Windows**: `.exe` في `src-tauri/target/release/`
- **Linux**: `.AppImage` أو `.deb` في `src-tauri/target/release/`
- **macOS**: `.app` في `src-tauri/target/release/`

---

**تم البناء بنجاح! 🎉**

