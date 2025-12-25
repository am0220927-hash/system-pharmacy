"""
سكريبت لبناء ملف تنفيذي (EXE) لنظام إدارة الصيدليات
"""
import PyInstaller.__main__
import os
import shutil
import subprocess
import sys

# التحقق من jaraco و platformdirs
print("🔍 التحقق من jaraco و platformdirs...")
try:
    import jaraco
    import platformdirs
    print("✅ jaraco و platformdirs مثبتان")
except ImportError:
    print("📦 تثبيت jaraco و platformdirs والتبعيات...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", 
                          "jaraco.classes", "jaraco.text", "jaraco.functools", 
                          "setuptools", "platformdirs"])

# تنظيف المجلدات السابقة
print("🧹 تنظيف المجلدات السابقة...")
if os.path.exists('build'):
    shutil.rmtree('build')
if os.path.exists('dist'):
    shutil.rmtree('dist')
if os.path.exists('__pycache__'):
    shutil.rmtree('__pycache__')

print("🔨 بدء بناء الملف التنفيذي...")

# إعدادات PyInstaller
PyInstaller.__main__.run([
    'app.py',
    '--name=PharmacyManagementSystem',
    '--onefile',
    '--windowed',
    '--add-data=templates;templates',
    '--add-data=static;static',
    '--hidden-import=flask',
    '--hidden-import=flask_sqlalchemy',
    '--hidden-import=flask_login',
    '--hidden-import=flask_wtf',
    '--hidden-import=werkzeug.security',
    '--hidden-import=werkzeug.utils',
    '--hidden-import=sqlalchemy',
    '--hidden-import=sqlalchemy.ext',
    '--hidden-import=sqlalchemy.orm',
    '--hidden-import=schedule',
    '--hidden-import=threading',
    '--hidden-import=re',
    '--hidden-import=json',
    '--hidden-import=dateutil',
    '--hidden-import=datetime',
    '--hidden-import=pkg_resources',
    '--hidden-import=jaraco',
    '--hidden-import=jaraco.classes',
    '--hidden-import=jaraco.text',
    '--hidden-import=jaraco.functools',
    '--hidden-import=setuptools',
    '--hidden-import=platformdirs',
    '--collect-all=flask',
    '--collect-all=werkzeug',
    '--collect-all=jinja2',
    '--collect-all=pkg_resources',
    '--noconsole',
    '--clean',
])

print("✅ تم بناء الملف التنفيذي بنجاح!")
print("📁 يمكنك العثور على الملف في مجلد 'dist'")

