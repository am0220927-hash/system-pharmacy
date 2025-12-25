#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
سكريبت تشغيل نظام إدارة الصيدليات
"""
import sys
import os
import subprocess
import webbrowser
import time

def check_dependencies():
    """التحقق من تثبيت المتطلبات"""
    try:
        import flask
        import flask_sqlalchemy
        import flask_login
        return True
    except ImportError:
        print("❌ بعض المتطلبات غير مثبتة")
        print("📦 جاري تثبيت المتطلبات...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
            print("✅ تم تثبيت المتطلبات بنجاح")
            return True
        except subprocess.CalledProcessError:
            print("❌ فشل تثبيت المتطلبات")
            return False

def main():
    print("=" * 50)
    print("🚀 تشغيل نظام إدارة الصيدليات")
    print("=" * 50)
    print()
    
    # التحقق من المتطلبات
    if not check_dependencies():
        input("اضغط Enter للخروج...")
        sys.exit(1)
    
    # فتح المتصفح بعد 2 ثانية
    def open_browser():
        time.sleep(2)
        webbrowser.open('http://localhost:5000')
    
    import threading
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    print("🚀 بدء تشغيل الخادم...")
    print("📍 المتصفح سيفتح تلقائياً على: http://localhost:5000")
    print()
    print("⚠️  اضغط Ctrl+C لإيقاف الخادم")
    print("=" * 50)
    print()
    
    # تشغيل التطبيق
    try:
        from app import app
        with app.app_context():
            from app import create_default_data
            create_default_data()
        app.run(debug=True, host='127.0.0.1', port=5000, use_reloader=False)
    except KeyboardInterrupt:
        print("\n\n🛑 تم إيقاف الخادم")
    except Exception as e:
        print(f"\n❌ حدث خطأ: {e}")
        input("اضغط Enter للخروج...")

if __name__ == '__main__':
    main()

