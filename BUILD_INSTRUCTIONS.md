# تعليمات بناء الملف التنفيذي (EXE)

## 📋 المتطلبات

1. **Python 3.7 أو أحدث** - يجب أن يكون مثبتاً على النظام
2. **pip** - مدير حزم Python
3. **PyInstaller** - سيتم تثبيته تلقائياً

## 🚀 طريقة البناء السريعة

### الطريقة 1: استخدام ملف Batch (الأسهل)

1. افتح Command Prompt أو PowerShell
2. انتقل إلى مجلد المشروع:
   ```bash
   cd "E:\New folder"
   ```
3. شغّل ملف البناء:
   ```bash
   build.bat
   ```

### الطريقة 2: استخدام Python Script

1. افتح Command Prompt
2. انتقل إلى مجلد المشروع
3. شغّل السكريبت:
   ```bash
   python build_exe.py
   ```

### الطريقة 3: استخدام PyInstaller مباشرة

1. ثبّت PyInstaller:
   ```bash
   pip install pyinstaller
   ```

2. شغّل الأمر:
   ```bash
   pyinstaller --name=PharmacyManagementSystem --onefile --windowed --add-data="templates;templates" --add-data="static;static" --hidden-import=flask --hidden-import=flask_sqlalchemy --hidden-import=flask_login --noconsole app.py
   ```

## 📁 الملفات المُنشأة

بعد البناء الناجح، ستجد:

- **dist/PharmacyManagementSystem.exe** - الملف التنفيذي الرئيسي
- **build/** - مجلد البناء المؤقت (يمكن حذفه)
- **PharmacyManagementSystem.spec** - ملف إعدادات PyInstaller

## 🎯 استخدام الملف التنفيذي

1. انسخ الملف `PharmacyManagementSystem.exe` من مجلد `dist`
2. يمكنك نقله إلى أي مكان على جهازك
3. شغّله بالنقر المزدوج
4. سيفتح المتصفح تلقائياً على `http://localhost:5000`

## ⚙️ خيارات البناء

### بناء مع نافذة كونسول (للتطوير):
```bash
pyinstaller --name=PharmacyManagementSystem --onefile --add-data="templates;templates" --add-data="static;static" app.py
```

### بناء بدون نافذة كونسول (للإنتاج):
```bash
pyinstaller --name=PharmacyManagementSystem --onefile --windowed --noconsole --add-data="templates;templates" --add-data="static;static" app.py
```

## 🔧 حل المشاكل الشائعة

### المشكلة: "PyInstaller not found"
**الحل**: ثبّت PyInstaller:
```bash
pip install pyinstaller
```

### المشكلة: "Module not found"
**الحل**: أضف الوحدة إلى `--hidden-import`:
```bash
--hidden-import=module_name
```

### المشكلة: الملفات الثابتة (templates, static) غير موجودة
**الحل**: تأكد من وجود المجلدات في نفس مكان `app.py`

### المشكلة: حجم الملف كبير جداً
**الحل**: هذا طبيعي لأن PyInstaller يضمّن Python وجميع المكتبات. الحجم المتوقع: 50-100 MB

## 📦 توزيع التطبيق

للتوزيع على أجهزة أخرى:

1. انسخ `PharmacyManagementSystem.exe` فقط
2. لا حاجة لتثبيت Python أو أي مكتبات
3. الملف يعمل بشكل مستقل

## 🎨 إضافة أيقونة

لإضافة أيقونة مخصصة:

1. احصل على ملف `.ico`
2. ضعه في مجلد المشروع
3. أضف `--icon=icon.ico` إلى أمر PyInstaller

## ⚡ تحسينات الأداء

- استخدم `--onefile` لملف واحد
- استخدم `--windowed` لإخفاء الكونسول
- استخدم `--upx-dir` لضغط الملف (اختياري)

## 📝 ملاحظات

- الملف التنفيذي يحتوي على Python كاملاً، لذلك حجمه كبير
- أول تشغيل قد يكون أبطأ قليلاً
- قاعدة البيانات `pharmacy.db` ستُنشأ تلقائياً في نفس مجلد الملف التنفيذي

---

**تم البناء بنجاح! 🎉**

