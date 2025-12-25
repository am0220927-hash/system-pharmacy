# 🔧 حل مشاكل البناء (jaraco و platformdirs)

## المشاكل المحتملة
```
ModuleNotFoundError: No module named 'jaraco'
ModuleNotFoundError: No module named 'platformdirs'
```

## الحل السريع ⚡

### 1. تثبيت جميع التبعيات المطلوبة:
```bash
pip install jaraco.classes jaraco.text jaraco.functools setuptools platformdirs
```

### 2. إعادة بناء الملف التنفيذي:
```bash
build.bat
```

## الحل الكامل

### الخطوة 1: تثبيت جميع المتطلبات
```bash
pip install -r requirements.txt
```

هذا سيُثبت تلقائياً:
- jaraco.classes
- jaraco.text
- jaraco.functools
- setuptools
- platformdirs

### الخطوة 2: التحقق من التثبيت
```bash
python -c "import jaraco; import platformdirs; print('جميع الحزم مثبتة بنجاح')"
```

### الخطوة 3: البناء
```bash
build.bat
```

## إذا استمرت المشكلة

### الحل البديل 1: استخدام ملف .spec
```bash
pyinstaller PharmacyManagementSystem.spec
```

### الحل البديل 2: تثبيت يدوي
```bash
pip install --upgrade setuptools
pip install jaraco.classes jaraco.text jaraco.functools platformdirs
pip install pyinstaller
```

### الحل البديل 3: تحديث PyInstaller
```bash
pip install --upgrade pyinstaller
```

## ملاحظات

- `jaraco` و `platformdirs` هما حزمتان مطلوبتان من قبل `pkg_resources`
- تم تحديث جميع ملفات البناء لتضمين jaraco و platformdirs تلقائياً
- إذا استمرت المشكلة، جرب الحلول البديلة أعلاه
- قد تظهر حزم أخرى مطلوبة - أضفها بنفس الطريقة

---

**بعد التثبيت، شغّل `build.bat` مرة أخرى** ✅

