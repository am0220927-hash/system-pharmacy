# ⚡ البدء السريع مع Tauri

## 🎯 الخطوات السريعة

### 1. تثبيت المتطلبات الأساسية

#### Node.js:
```bash
# تحميل من https://nodejs.org
# أو استخدام Chocolatey
choco install nodejs
```

#### Rust:
```bash
# تحميل من https://rustup.rs
# أو تشغيل:
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

#### Python:
```bash
# تأكد من تثبيت Python 3.7+
python --version
```

### 2. تثبيت Dependencies

```bash
# npm dependencies
npm install

# Python dependencies
pip install -r requirements.txt
```

### 3. التشغيل

```bash
# وضع التطوير
dev_tauri.bat

# أو
npm run dev
```

### 4. البناء

```bash
# بناء للإنتاج
build_tauri.bat

# أو
npm run build
```

## 📁 الملفات المُنشأة

بعد البناء:
- **Windows**: `src-tauri/target/release/pharmacy-management-system.exe`
- **Linux**: `src-tauri/target/release/pharmacy-management-system`
- **macOS**: `src-tauri/target/release/pharmacy-management-system.app`

## ⚠️ ملاحظات مهمة

1. **أول بناء**: قد يستغرق 10-20 دقيقة (تحميل Rust dependencies)
2. **البناءات التالية**: أسرع بكثير (2-5 دقائق)
3. **الإنترنت**: مطلوب للبناء الأول (تحميل Rust crates)

## 🐛 مشاكل شائعة

### "Rust not found"
```bash
# تثبيت Rust
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

### "Node.js not found"
```bash
# تثبيت Node.js من https://nodejs.org
```

### "Failed to compile"
```bash
# تحديث Rust
rustup update

# تنظيف
cd src-tauri
cargo clean
cd ..
npm run build
```

---

**جاهز للبدء! 🚀**

