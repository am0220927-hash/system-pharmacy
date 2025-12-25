from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta, date
import os
import sys
import json
import schedule
import time
import threading
from typing import Dict, List, Any

# تحديد المسار الأساسي للتطبيق (يعمل مع الملف التنفيذي)
if getattr(sys, 'frozen', False):
    # إذا كان التطبيق مجمّع كملف تنفيذي
    base_path = sys._MEIPASS
    app_path = os.path.dirname(sys.executable)
else:
    # إذا كان التطبيق يعمل كسكريبت Python
    base_path = os.path.dirname(os.path.abspath(__file__))
    app_path = base_path

app = Flask(__name__, template_folder=os.path.join(base_path, 'templates'),
            static_folder=os.path.join(base_path, 'static'))
app.config['SECRET_KEY'] = 'pharmacy_management_system_2024'
# قاعدة البيانات في نفس مجلد الملف التنفيذي
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(app_path, "pharmacy.db")}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# نماذج قاعدة البيانات
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # doctor, pharmacist, employee
    full_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

class Medicine(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    generic_name = db.Column(db.String(100))
    manufacturer = db.Column(db.String(100))
    category = db.Column(db.String(50))
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    quantity = db.Column(db.Integer, default=0)
    min_quantity = db.Column(db.Integer, default=10)  # الحد الأدنى للتنبيه
    expiry_date = db.Column(db.Date)
    batch_number = db.Column(db.String(50))
    requires_prescription = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Sale(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(100))
    customer_phone = db.Column(db.String(20))
    total_amount = db.Column(db.Float, nullable=False)
    discount = db.Column(db.Float, default=0)
    final_amount = db.Column(db.Float, nullable=False)
    payment_method = db.Column(db.String(20), default='cash')  # cash, card, insurance
    prescription_id = db.Column(db.String(50))  # رقم الروشتة
    doctor_name = db.Column(db.String(100))
    sold_by = db.Column(db.Integer, db.ForeignKey('user.id'))
    sale_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    # العلاقة مع المستخدم
    seller = db.relationship('User', backref='sales')

class SaleItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sale_id = db.Column(db.Integer, db.ForeignKey('sale.id'), nullable=False)
    medicine_id = db.Column(db.Integer, db.ForeignKey('medicine.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Float, nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    
    # العلاقات
    sale = db.relationship('Sale', backref='items')
    medicine = db.relationship('Medicine', backref='sale_items')

class Supplier(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    contact_person = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    address = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Purchase(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    supplier_id = db.Column(db.Integer, db.ForeignKey('supplier.id'), nullable=False)
    invoice_number = db.Column(db.String(50))
    total_amount = db.Column(db.Float, nullable=False)
    purchase_date = db.Column(db.DateTime, default=datetime.utcnow)
    received_by = db.Column(db.Integer, db.ForeignKey('user.id'))
    notes = db.Column(db.Text)
    
    # العلاقات
    supplier = db.relationship('Supplier', backref='purchases')
    receiver = db.relationship('User', backref='purchases')

class PurchaseItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    purchase_id = db.Column(db.Integer, db.ForeignKey('purchase.id'), nullable=False)
    medicine_id = db.Column(db.Integer, db.ForeignKey('medicine.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_cost = db.Column(db.Float, nullable=False)
    total_cost = db.Column(db.Float, nullable=False)
    expiry_date = db.Column(db.Date)
    batch_number = db.Column(db.String(50))
    
    # العلاقات
    purchase = db.relationship('Purchase', backref='items')
    medicine = db.relationship('Medicine', backref='purchase_items')

class AIConversation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    message = db.Column(db.Text, nullable=False)
    response = db.Column(db.Text, nullable=False)
    action_taken = db.Column(db.String(100))  # نوع الإجراء المتخذ
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # العلاقة
    user = db.relationship('User', backref='ai_conversations')

class AIReport(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    report_type = db.Column(db.String(50), nullable=False)  # daily, weekly, monthly
    report_date = db.Column(db.Date, nullable=False)
    content = db.Column(db.Text, nullable=False)
    insights = db.Column(db.Text)  # رؤى الذكاء الاصطناعي
    recommendations = db.Column(db.Text)  # توصيات
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# نماذج جديدة للميزات الذكية
class Patient(db.Model):
    """نموذج المرضى لمتابعة العلاج"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), unique=True)
    email = db.Column(db.String(120))
    age = db.Column(db.Integer)
    gender = db.Column(db.String(10))  # male, female
    medical_history = db.Column(db.Text)  # تاريخ طبي
    allergies = db.Column(db.Text)  # الحساسيات
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # العلاقات
    prescriptions = db.relationship('Prescription', backref='patient', lazy=True)
    follow_ups = db.relationship('PatientFollowUp', backref='patient', lazy=True)

class Prescription(db.Model):
    """نموذج الروشتات"""
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'))
    prescription_number = db.Column(db.String(50), unique=True)
    doctor_name = db.Column(db.String(100))
    diagnosis = db.Column(db.Text)  # التشخيص
    prescription_text = db.Column(db.Text)  # نص الروشتة
    prescription_image = db.Column(db.String(200))  # صورة الروشتة
    status = db.Column(db.String(20), default='pending')  # pending, filled, cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # العلاقات
    items = db.relationship('PrescriptionItem', backref='prescription', lazy=True, cascade='all, delete-orphan')

class PrescriptionItem(db.Model):
    """عناصر الروشتة (الأدوية المطلوبة)"""
    id = db.Column(db.Integer, primary_key=True)
    prescription_id = db.Column(db.Integer, db.ForeignKey('prescription.id'), nullable=False)
    medicine_id = db.Column(db.Integer, db.ForeignKey('medicine.id'))
    medicine_name = db.Column(db.String(100))  # اسم الدواء من الروشتة
    dosage = db.Column(db.String(100))  # الجرعة
    form = db.Column(db.String(50))  # شكل الدواء (Caps, Syrup, Tabs)
    quantity = db.Column(db.Integer)
    duration_days = db.Column(db.Integer)  # عدد أيام العلاج
    instructions = db.Column(db.Text)  # التعليمات
    filled = db.Column(db.Boolean, default=False)  # تم صرفه أم لا

class PatientFollowUp(db.Model):
    """متابعة المرضى بعد الشراء"""
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    sale_id = db.Column(db.Integer, db.ForeignKey('sale.id'))
    prescription_id = db.Column(db.Integer, db.ForeignKey('prescription.id'))
    follow_up_date = db.Column(db.Date, nullable=False)
    reminder_sent = db.Column(db.Boolean, default=False)
    improvement_status = db.Column(db.String(20))  # better, same, worse, not_responded
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class TreatmentPackage(db.Model):
    """باكدجات العلاج الجاهزة"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)  # باكدج علاج البرد
    description = db.Column(db.Text)
    category = db.Column(db.String(50))  # cold, anemia, pregnancy, etc.
    price = db.Column(db.Float, nullable=False)
    discount_percentage = db.Column(db.Float, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # العلاقات
    items = db.relationship('PackageItem', backref='package', lazy=True, cascade='all, delete-orphan')

class PackageItem(db.Model):
    """عناصر الباكدج"""
    id = db.Column(db.Integer, primary_key=True)
    package_id = db.Column(db.Integer, db.ForeignKey('treatment_package.id'), nullable=False)
    medicine_id = db.Column(db.Integer, db.ForeignKey('medicine.id'))
    quantity = db.Column(db.Integer, default=1)
    role = db.Column(db.String(50))  # main, supplement, accessory

class SmartShelf(db.Model):
    """نظام الرف الذكي"""
    id = db.Column(db.Integer, primary_key=True)
    shelf_name = db.Column(db.String(100), nullable=False)
    shelf_location = db.Column(db.String(100))  # موقع الرف
    barcode = db.Column(db.String(100), unique=True)
    rfid_tag = db.Column(db.String(100), unique=True)
    current_quantity = db.Column(db.Integer, default=0)
    expected_quantity = db.Column(db.Integer, default=0)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # العلاقة مع الدواء
    medicine_id = db.Column(db.Integer, db.ForeignKey('medicine.id'))
    medicine = db.relationship('Medicine', backref='shelves')

class DemandForecast(db.Model):
    """التنبؤ بالاحتياجات"""
    id = db.Column(db.Integer, primary_key=True)
    medicine_id = db.Column(db.Integer, db.ForeignKey('medicine.id'), nullable=False)
    forecast_date = db.Column(db.Date, nullable=False)
    predicted_demand = db.Column(db.Integer, nullable=False)
    confidence_level = db.Column(db.Float)  # مستوى الثقة في التنبؤ
    factors = db.Column(db.Text)  # العوامل المؤثرة (JSON)
    season = db.Column(db.String(20))  # winter, spring, summer, fall
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    medicine = db.relationship('Medicine', backref='forecasts')

class MarketPrice(db.Model):
    """أسعار السوق"""
    id = db.Column(db.Integer, primary_key=True)
    medicine_id = db.Column(db.Integer, db.ForeignKey('medicine.id'), nullable=False)
    market_price = db.Column(db.Float, nullable=False)
    source = db.Column(db.String(100))  # مصدر السعر
    price_change = db.Column(db.Float, default=0)  # التغيير في السعر
    is_available = db.Column(db.Boolean, default=True)  # متوفر في السوق
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    medicine = db.relationship('Medicine', backref='market_prices')

class CompetitorAnalysis(db.Model):
    """تحليل المنافسين"""
    id = db.Column(db.Integer, primary_key=True)
    competitor_name = db.Column(db.String(100))
    location = db.Column(db.String(200))
    analysis_date = db.Column(db.Date, nullable=False)
    top_medicines = db.Column(db.Text)  # JSON
    average_prices = db.Column(db.Text)  # JSON
    market_share = db.Column(db.Float)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# إضافة دوال مساعدة للقوالب
@app.template_global()
def moment():
    return datetime.now()

@app.template_filter('datetime')
def datetime_filter(dt):
    return dt.strftime('%Y-%m-%d %H:%M:%S')

# إضافة متغيرات للقوالب
@app.context_processor
def inject_template_vars():
    return {
        'today': date.today(),
        'timedelta': timedelta
    }

# نظام الذكاء الاصطناعي المساعد
class PharmacyAI:
    def __init__(self):
        self.name = "مساعد الصيدلية الذكي"
        self.capabilities = [
            "إدارة المخزون",
            "تحليل المبيعات", 
            "إنشاء التقارير",
            "تنبيهات الأدوية",
            "توصيات الشراء",
            "تحليل الاتجاهات"
        ]
    
    def process_message(self, message: str, user_id: int) -> Dict[str, Any]:
        """معالجة رسالة المستخدم وإرجاع الرد والإجراءات"""
        message_lower = message.lower()
        
        # تحليل نوع الطلب - أولوية للطلبات المحددة
        # الأسئلة الصيدلانية أولاً
        if any(word in message_lower for word in ['ينفع', 'يتعارض', 'بديل', 'سكر', 'ضغط', 'برد', 'حساسية', 'أنيميا', 'عميل عنده']):
            return self._handle_pharmacy_question(message, user_id)
        elif any(word in message_lower for word in ['أضف', 'إضافة', 'دواء جديد', 'منتج جديد', 'add medicine']):
            return self._handle_add_medicine_request(message, user_id)
        elif any(word in message_lower for word in ['تقرير', 'إحصائيات', 'مبيعات']):
            return self._handle_report_request(message, user_id)
        elif any(word in message_lower for word in ['مخزون', 'أدوية', 'كمية']):
            return self._handle_inventory_request(message, user_id)
        elif any(word in message_lower for word in ['نفد', 'ناقص', 'منتهي']):
            return self._handle_alerts_request(message, user_id)
        elif any(word in message_lower for word in ['بيع', 'شراء', 'عميل']):
            return self._handle_sales_request(message, user_id)
        elif any(word in message_lower for word in ['تنبؤ', 'احتياجات', 'forecast', 'predict']):
            return self._handle_forecast_request(message, user_id)
        else:
            return self._handle_general_request(message, user_id)
    
    def _handle_forecast_request(self, message: str, user_id: int) -> Dict[str, Any]:
        """معالجة طلبات التنبؤ بالاحتياجات"""
        # الحصول على التوصيات
        recommendations = []
        medicines = Medicine.query.filter(Medicine.quantity > 0).limit(20).all()
        
        for medicine in medicines:
            forecast = forecaster.forecast_demand(medicine.id, days_ahead=30)
            if forecast and forecast['recommended_order'] > 0:
                recommendations.append({
                    'name': medicine.name,
                    'current': forecast['current_stock'],
                    'predicted': forecast['predicted_demand'],
                    'recommended': forecast['recommended_order']
                })
        
        if recommendations:
            response = "🔮 **التنبؤ بالاحتياجات للشهر القادم**\n\n"
            response += "**توصيات الشراء:**\n"
            for i, rec in enumerate(recommendations[:10], 1):
                response += f"{i}. {rec['name']}: المخزون الحالي {rec['current']}، المتوقع {rec['predicted']}، يُنصح بطلب {rec['recommended']}\n"
        else:
            response = "✅ المخزون الحالي كافٍ للشهر القادم"
        
        # الحصول على الأدوية الأكثر مبيعاً
        hot_selling = forecaster.get_hot_selling_medicines()
        if hot_selling:
            response += "\n\n🔥 **الأدوية الأكثر مبيعاً (Hot Selling):**\n"
            for i, med in enumerate(hot_selling[:5], 1):
                response += f"{i}. {med['name']}: {med['sold']} وحدة\n"
        
        # الأدوية بطيئة الحركة
        slow_moving = forecaster.get_slow_moving_medicines()
        if slow_moving:
            response += "\n\n⚠️ **أدوية قد تكدس (بطيئة الحركة):**\n"
            for i, med in enumerate(slow_moving[:5], 1):
                response += f"{i}. {med['name']}: {med['stock']} وحدة متبقية\n"
        
        return {
            'response': response,
            'action': 'forecast',
            'data': {
                'recommendations': recommendations[:10],
                'hot_selling': hot_selling[:5],
                'slow_moving': slow_moving[:5]
            }
        }
    
    def _handle_report_request(self, message: str, user_id: int) -> Dict[str, Any]:
        """معالجة طلبات التقارير"""
        today = date.today()
        
        # تقرير المبيعات اليوم
        today_sales = Sale.query.filter(db.func.date(Sale.sale_date) == today).all()
        today_revenue = sum(sale.final_amount for sale in today_sales)
        
        # الأدوية الأكثر مبيعاً
        top_medicines = db.session.query(
            Medicine.name,
            db.func.sum(SaleItem.quantity).label('total_sold')
        ).join(SaleItem).join(Sale).filter(
            db.func.date(Sale.sale_date) == today
        ).group_by(Medicine.id).order_by(
            db.func.sum(SaleItem.quantity).desc()
        ).limit(5).all()
        
        response = f"""📊 **تقرير المبيعات اليومي - {today.strftime('%Y-%m-%d')}**

💰 **الإيرادات**: {today_revenue:.2f} جنيه
🛒 **عدد المبيعات**: {len(today_sales)} عملية بيع

🏆 **الأدوية الأكثر مبيعاً اليوم**:"""
        
        for i, (name, quantity) in enumerate(top_medicines, 1):
            response += f"\n{i}. {name}: {quantity} وحدة"
        
        if not top_medicines:
            response += "\nلا توجد مبيعات اليوم بعد"
        
        return {
            'response': response,
            'action': 'generate_report',
            'data': {
                'revenue': today_revenue,
                'sales_count': len(today_sales),
                'top_medicines': top_medicines
            }
        }
    
    def _handle_inventory_request(self, message: str, user_id: int) -> Dict[str, Any]:
        """معالجة طلبات المخزون"""
        total_medicines = Medicine.query.count()
        low_stock = Medicine.query.filter(Medicine.quantity <= Medicine.min_quantity).all()
        expired = Medicine.query.filter(Medicine.expiry_date <= date.today()).all()
        
        response = f"""📦 **حالة المخزون الحالية**

📊 **إجمالي الأدوية**: {total_medicines} دواء
⚠️ **مخزون منخفض**: {len(low_stock)} دواء
🚫 **منتهية الصلاحية**: {len(expired)} دواء

"""
        
        if low_stock:
            response += "🔴 **أدوية تحتاج إعادة تموين**:\n"
            for med in low_stock[:5]:
                response += f"• {med.name}: {med.quantity} متبقي (الحد الأدنى: {med.min_quantity})\n"
        
        if expired:
            response += "\n🚨 **أدوية منتهية الصلاحية**:\n"
            for med in expired[:3]:
                response += f"• {med.name}: انتهت في {med.expiry_date}\n"
        
        return {
            'response': response,
            'action': 'inventory_check',
            'data': {
                'total': total_medicines,
                'low_stock': len(low_stock),
                'expired': len(expired)
            }
        }
    
    def _handle_alerts_request(self, message: str, user_id: int) -> Dict[str, Any]:
        """معالجة طلبات التنبيهات"""
        # الأدوية التي تنتهي قريباً
        expiring_soon = Medicine.query.filter(
            Medicine.expiry_date <= (date.today() + timedelta(days=30)),
            Medicine.expiry_date > date.today()
        ).all()
        
        # الأدوية نفدت من المخزون
        out_of_stock = Medicine.query.filter(Medicine.quantity == 0).all()
        
        response = "🚨 **تنبيهات مهمة**\n\n"
        
        if out_of_stock:
            response += f"🔴 **نفد المخزون** ({len(out_of_stock)} دواء):\n"
            for med in out_of_stock[:5]:
                response += f"• {med.name}\n"
        
        if expiring_soon:
            response += f"\n⏰ **تنتهي قريباً** ({len(expiring_soon)} دواء):\n"
            for med in expiring_soon[:5]:
                days_left = (med.expiry_date - date.today()).days
                response += f"• {med.name}: {days_left} يوم متبقي\n"
        
        if not out_of_stock and not expiring_soon:
            response += "✅ لا توجد تنبيهات عاجلة حالياً"
        
        return {
            'response': response,
            'action': 'check_alerts',
            'data': {
                'out_of_stock': len(out_of_stock),
                'expiring_soon': len(expiring_soon)
            }
        }
    
    def _handle_sales_request(self, message: str, user_id: int) -> Dict[str, Any]:
        """معالجة طلبات المبيعات"""
        today = date.today()
        week_ago = today - timedelta(days=7)
        
        # مبيعات الأسبوع
        week_sales = Sale.query.filter(Sale.sale_date >= week_ago).all()
        week_revenue = sum(sale.final_amount for sale in week_sales)
        
        # متوسط البيع اليومي
        daily_avg = week_revenue / 7 if week_sales else 0
        
        response = f"""💼 **تحليل المبيعات**

📈 **مبيعات الأسبوع**: {week_revenue:.2f} جنيه
📊 **عدد العمليات**: {len(week_sales)} عملية
📉 **متوسط يومي**: {daily_avg:.2f} جنيه

"""
        
        # أفضل أيام المبيعات
        daily_sales = {}
        for sale in week_sales:
            day = sale.sale_date.strftime('%A')
            daily_sales[day] = daily_sales.get(day, 0) + sale.final_amount
        
        if daily_sales:
            best_day = max(daily_sales, key=daily_sales.get)
            response += f"🏆 **أفضل يوم**: {best_day} ({daily_sales[best_day]:.2f} جنيه)"
        
        return {
            'response': response,
            'action': 'sales_analysis',
            'data': {
                'week_revenue': week_revenue,
                'week_sales_count': len(week_sales),
                'daily_average': daily_avg
            }
        }
    
    def _handle_general_request(self, message: str, user_id: int) -> Dict[str, Any]:
        """معالجة الطلبات العامة"""
        message_lower = message.lower()
        
        # التحقق من طلب إضافة دواء
        if any(word in message_lower for word in ['أضف', 'إضافة', 'دواء جديد', 'منتج جديد', 'add medicine', 'add product']):
            return self._handle_add_medicine_request(message, user_id)
        
        response = f"""👋 مرحباً! أنا {self.name}

يمكنني مساعدتك في:
🔹 إنشاء التقارير اليومية
🔹 مراقبة المخزون
🔹 إضافة أدوية جديدة
🔹 تحليل المبيعات
🔹 إرسال التنبيهات
🔹 تقديم التوصيات

جرب أن تسألني:
• "أضف دواء جديد"
• "أعطني تقرير المبيعات اليوم"
• "ما حالة المخزون؟"
• "هل هناك أدوية نفدت؟"
• "أعطني إحصائيات الأسبوع"
"""
        
        return {
            'response': response,
            'action': 'general_help',
            'data': {}
        }
    
    def _handle_add_medicine_request(self, message: str, user_id: int) -> Dict[str, Any]:
        """معالجة طلب إضافة دواء جديد"""
        # التحقق من الصلاحيات
        user = User.query.get(user_id)
        if user and user.role not in ['pharmacist', 'employee']:
            return {
                'response': '❌ عذراً، ليس لديك صلاحية لإضافة الأدوية. يجب أن تكون صيدلي أو موظف.',
                'action': 'permission_denied',
                'data': {}
            }
        
        # محاولة استخراج المعلومات من النص
        import re
        
        # البحث عن اسم الدواء
        name_match = re.search(r'(?:اسمه|اسم|name)[\s:]*([^،,،\n]+)', message, re.IGNORECASE)
        name = name_match.group(1).strip() if name_match else None
        
        # البحث عن السعر
        price_match = re.search(r'(?:السعر|سعر|price)[\s:]*(\d+\.?\d*)', message, re.IGNORECASE)
        price = float(price_match.group(1)) if price_match else None
        
        # البحث عن الكمية
        quantity_match = re.search(r'(?:الكمية|كمية|quantity)[\s:]*(\d+)', message, re.IGNORECASE)
        quantity = int(quantity_match.group(1)) if quantity_match else None
        
        # البحث عن تاريخ الانتهاء
        date_match = re.search(r'(?:ينتهي|انتهاء|expiry|expires)[\s:]*(\d{4}-\d{2}-\d{2})', message)
        expiry_date = date_match.group(1) if date_match else None
        
        # إذا تم استخراج جميع المعلومات، إضافة الدواء مباشرة
        if name and price and quantity and expiry_date:
            try:
                medicine = Medicine(
                    name=name,
                    price=price,
                    quantity=quantity,
                    min_quantity=10,
                    expiry_date=datetime.strptime(expiry_date, '%Y-%m-%d').date()
                )
                db.session.add(medicine)
                db.session.commit()
                
                return {
                    'response': f'✅ تم إضافة الدواء "{name}" بنجاح!\n\n📊 التفاصيل:\n• السعر: {price} جنيه\n• الكمية: {quantity}\n• تاريخ الانتهاء: {expiry_date}',
                    'action': 'medicine_added',
                    'data': {
                        'medicine_id': medicine.id,
                        'name': name
                    }
                }
            except Exception as e:
                return {
                    'response': f'❌ حدث خطأ أثناء إضافة الدواء: {str(e)}',
                    'action': 'error',
                    'data': {}
                }
        
        # إذا لم يتم استخراج جميع المعلومات، عرض النموذج
        response = """💊 **إضافة دواء جديد**

سأساعدك في إضافة دواء جديد للمخزون.

**يمكنك:**
1. ملء النموذج الذي سيظهر أدناه
2. أو إخباري بالتفاصيل مباشرة

**مثال:** "أضف دواء اسمه بنادول، السعر 15 جنيه، الكمية 50، ينتهي في 2025-12-31"

**المعلومات المطلوبة:**
• اسم الدواء
• السعر بالجنيه
• الكمية الحالية
• تاريخ انتهاء الصلاحية (YYYY-MM-DD)
"""
        
        return {
            'response': response,
            'action': 'add_medicine',
            'data': {
                'show_form': True,
                'extracted_data': {
                    'name': name,
                    'price': price,
                    'quantity': quantity,
                    'expiry_date': expiry_date
                } if any([name, price, quantity, expiry_date]) else None
            }
        }
    
    def generate_daily_report(self) -> str:
        """إنشاء تقرير يومي تلقائي"""
        today = date.today()
        
        # جمع البيانات
        today_sales = Sale.query.filter(db.func.date(Sale.sale_date) == today).all()
        today_revenue = sum(sale.final_amount for sale in today_sales)
        
        low_stock = Medicine.query.filter(Medicine.quantity <= Medicine.min_quantity).count()
        expired = Medicine.query.filter(Medicine.expiry_date <= today).count()
        
        # إنشاء التقرير
        report = f"""📊 التقرير اليومي التلقائي - {today.strftime('%Y-%m-%d')}

💰 إيرادات اليوم: {today_revenue:.2f} جنيه
🛒 عدد المبيعات: {len(today_sales)}
⚠️ مخزون منخفض: {low_stock} دواء
🚫 منتهية الصلاحية: {expired} دواء

📈 التوصيات:
"""
        
        if low_stock > 0:
            report += f"• إعادة تموين {low_stock} دواء\n"
        if expired > 0:
            report += f"• إزالة {expired} دواء منتهي الصلاحية\n"
        if today_revenue == 0:
            report += "• لا توجد مبيعات اليوم - مراجعة الأسعار والتسويق\n"
        
        if low_stock == 0 and expired == 0 and today_revenue > 0:
            report += "• الوضع ممتاز! استمر على هذا الأداء\n"
        
        return report
    
    def _handle_pharmacy_question(self, message: str, user_id: int) -> Dict[str, Any]:
        """معالجة الأسئلة الصيدلانية المتقدمة"""
        message_lower = message.lower()
        
        # سؤال عن تعارض الأدوية
        if any(word in message_lower for word in ['تعارض', 'يتعارض', 'ينفع', 'يأخذ', 'مع']):
            return self._handle_drug_interaction(message, user_id)
        
        # سؤال عن بديل أرخص
        if any(word in message_lower for word in ['بديل', 'أرخص', 'cheaper', 'alternative']):
            return self._handle_medicine_alternative(message, user_id)
        
        # سؤال عن دواء لمرض معين
        if any(word in message_lower for word in ['سكر', 'ضغط', 'برد', 'حساسية', 'أنيميا']):
            return self._handle_condition_medicine(message, user_id)
        
        # سؤال عام صيدلاني
        return {
            'response': """💊 **مساعد الصيدلي الذكي**

يمكنني مساعدتك في:
• التحقق من تعارض الأدوية
• إيجاد بدائل أرخص
• اقتراح أدوية للحالات المرضية
• معلومات عن الجرعات والاستخدام

**أمثلة:**
• "عندي عميل عنده سكر وبيسأل على كذا... ينفع؟"
• "إيه بديل الدواء ده الأرخص؟"
• "هل الدوا ده يتعارض مع ده؟"
""",
            'action': 'pharmacy_help',
            'data': {}
        }
    
    def _handle_drug_interaction(self, message: str, user_id: int) -> Dict[str, Any]:
        """التحقق من تعارض الأدوية"""
        # استخراج أسماء الأدوية من الرسالة
        import re
        medicines = re.findall(r'([أ-يA-Za-z\s]+)', message)
        
        if len(medicines) < 2:
            return {
                'response': '⚠️ يرجى ذكر اسمي الدواءين للتحقق من التعارض',
                'action': 'need_more_info',
                'data': {}
            }
        
        # قاعدة بيانات بسيطة للتعارضات (يمكن تحسينها)
        interactions = {
            'warfarin': ['aspirin', 'ibuprofen', 'naproxen'],
            'aspirin': ['warfarin', 'ibuprofen'],
            'metformin': ['alcohol'],
        }
        
        med1, med2 = medicines[0].lower(), medicines[1].lower()
        
        # التحقق من التعارض
        has_interaction = False
        for drug, conflicts in interactions.items():
            if drug in med1 or drug in med2:
                for conflict in conflicts:
                    if conflict in med1 or conflict in med2:
                        has_interaction = True
                        break
        
        if has_interaction:
            response = f"""⚠️ **تحذير: تعارض محتمل**

الدواءان "{med1}" و "{med2}" قد يتعارضان معاً.

**التوصية:**
• استشر الطبيب قبل الجمع بينهما
• راقب الأعراض الجانبية
• قد تحتاج تعديل الجرعة
"""
        else:
            response = f"""✅ **لا يوجد تعارض معروف**

الدواءان "{med1}" و "{med2}" آمنان للاستخدام معاً.

**ملاحظة:** استشر الطبيب دائماً للتأكد.
"""
        
        return {
            'response': response,
            'action': 'drug_interaction_check',
            'data': {'medicines': [med1, med2], 'has_interaction': has_interaction}
        }
    
    def _handle_medicine_alternative(self, message: str, user_id: int) -> Dict[str, Any]:
        """إيجاد بديل أرخص لدواء"""
        import re
        medicine_name = re.search(r'([أ-يA-Za-z\s]+)', message)
        
        if not medicine_name:
            return {
                'response': '⚠️ يرجى ذكر اسم الدواء للبحث عن بديل',
                'action': 'need_more_info',
                'data': {}
            }
        
        med_name = medicine_name.group(1).strip()
        
        # البحث عن أدوية في نفس الفئة
        medicine = Medicine.query.filter(
            db.or_(
                Medicine.name.contains(med_name),
                Medicine.generic_name.contains(med_name)
            )
        ).first()
        
        if medicine:
            # البحث عن بدائل أرخص في نفس الفئة
            alternatives = Medicine.query.filter(
                Medicine.category == medicine.category,
                Medicine.price < medicine.price,
                Medicine.id != medicine.id
            ).order_by(Medicine.price).limit(3).all()
            
            if alternatives:
                response = f"""💰 **بدائل أرخص لـ "{med_name}"**

**السعر الحالي:** {medicine.price:.2f} جنيه

**البدائل المتاحة:**
"""
                for alt in alternatives:
                    savings = medicine.price - alt.price
                    response += f"• {alt.name}: {alt.price:.2f} جنيه (توفير {savings:.2f} جنيه)\n"
            else:
                response = f"""ℹ️ **لا توجد بدائل أرخص متاحة**

الدواء "{med_name}" بسعر {medicine.price:.2f} جنيه هو الأرخص في فئته.
"""
        else:
            response = f"""❓ **لم أجد الدواء "{med_name}"**

يرجى التحقق من الاسم أو إضافته للمخزون أولاً.
"""
        
        return {
            'response': response,
            'action': 'find_alternative',
            'data': {'medicine': med_name}
        }
    
    def _handle_condition_medicine(self, message: str, user_id: int) -> Dict[str, Any]:
        """اقتراح أدوية للحالات المرضية"""
        message_lower = message.lower()
        
        conditions = {
            'سكر': ['metformin', 'insulin', 'glibenclamide'],
            'ضغط': ['amlodipine', 'lisinopril', 'atenolol'],
            'برد': ['paracetamol', 'decongestant', 'cough syrup'],
            'حساسية': ['antihistamine', 'loratadine', 'cetirizine'],
            'أنيميا': ['iron supplement', 'folic acid', 'vitamin b12']
        }
        
        condition = None
        for key in conditions.keys():
            if key in message_lower:
                condition = key
                break
        
        if condition:
            # البحث عن أدوية في المخزون
            suggested_meds = Medicine.query.filter(
                db.or_(*[Medicine.name.contains(med) for med in conditions[condition]])
            ).limit(3).all()
            
            response = f"""💊 **اقتراحات لعلاج {condition}**

**الأدوية المقترحة:**
"""
            if suggested_meds:
                for med in suggested_meds:
                    response += f"• {med.name}: {med.price:.2f} جنيه (متوفر: {med.quantity})\n"
            else:
                response += "• لا توجد أدوية متاحة حالياً في المخزون\n"
                response += f"• يوصى بإضافة: {', '.join(conditions[condition])}\n"
        else:
            response = "❓ يرجى تحديد الحالة المرضية (سكر، ضغط، برد، حساسية، أنيميا)"
        
        return {
            'response': response,
            'action': 'suggest_medicine',
            'data': {'condition': condition}
        }

# نظام التنبؤ بالاحتياجات
class DemandForecaster:
    """نظام ذكي للتنبؤ بالاحتياجات"""
    
    @staticmethod
    def get_season() -> str:
        """تحديد الفصل الحالي"""
        month = datetime.now().month
        if month in [12, 1, 2]:
            return 'winter'
        elif month in [3, 4, 5]:
            return 'spring'
        elif month in [6, 7, 8]:
            return 'summer'
        else:
            return 'fall'
    
    @staticmethod
    def forecast_demand(medicine_id: int, days_ahead: int = 30) -> Dict[str, Any]:
        """التنبؤ بالطلب على دواء معين"""
        medicine = Medicine.query.get(medicine_id)
        if not medicine:
            return None
        
        # تحليل المبيعات السابقة
        month_ago = date.today() - timedelta(days=30)
        sales_items = db.session.query(SaleItem).join(Sale).filter(
            SaleItem.medicine_id == medicine_id,
            Sale.sale_date >= month_ago
        ).all()
        
        total_sold = sum(item.quantity for item in sales_items)
        daily_avg = total_sold / 30 if sales_items else 0
        
        # تعديل حسب الفصل
        season = DemandForecaster.get_season()
        season_multipliers = {
            'winter': {'cold_medicine': 1.5, 'allergy_medicine': 0.7},
            'spring': {'cold_medicine': 0.8, 'allergy_medicine': 1.8},
            'summer': {'cold_medicine': 0.6, 'allergy_medicine': 1.2},
            'fall': {'cold_medicine': 0.9, 'allergy_medicine': 1.0}
        }
        
        multiplier = 1.0
        if 'cold' in medicine.category.lower() or 'برد' in medicine.name.lower():
            multiplier = season_multipliers[season].get('cold_medicine', 1.0)
        elif 'allergy' in medicine.category.lower() or 'حساسية' in medicine.name.lower():
            multiplier = season_multipliers[season].get('allergy_medicine', 1.0)
        
        predicted_demand = int(daily_avg * days_ahead * multiplier)
        
        # حفظ التنبؤ
        forecast = DemandForecast(
            medicine_id=medicine_id,
            forecast_date=date.today() + timedelta(days=days_ahead),
            predicted_demand=predicted_demand,
            confidence_level=0.75 if sales_items else 0.5,
            season=season,
            factors=json.dumps({
                'daily_avg': daily_avg,
                'multiplier': multiplier,
                'total_sold_month': total_sold
            })
        )
        db.session.add(forecast)
        db.session.commit()
        
        return {
            'predicted_demand': predicted_demand,
            'current_stock': medicine.quantity,
            'recommended_order': max(0, predicted_demand - medicine.quantity),
            'confidence': 0.75 if sales_items else 0.5,
            'season': season
        }
    
    @staticmethod
    def get_hot_selling_medicines(days: int = 7) -> List[Dict]:
        """الأدوية الأكثر مبيعاً"""
        days_ago = date.today() - timedelta(days=days)
        
        top_meds = db.session.query(
            Medicine.id,
            Medicine.name,
            db.func.sum(SaleItem.quantity).label('total_sold')
        ).join(SaleItem).join(Sale).filter(
            Sale.sale_date >= days_ago
        ).group_by(Medicine.id).order_by(
            db.func.sum(SaleItem.quantity).desc()
        ).limit(20).all()
        
        return [{'id': m.id, 'name': m.name, 'sold': m.total_sold} for m in top_meds]
    
    @staticmethod
    def get_slow_moving_medicines(days: int = 90) -> List[Dict]:
        """الأدوية بطيئة الحركة (قد تكدس)"""
        days_ago = date.today() - timedelta(days=days)
        
        # الأدوية التي لم تُبَع في آخر 90 يوم
        sold_med_ids = db.session.query(SaleItem.medicine_id).join(Sale).filter(
            Sale.sale_date >= days_ago
        ).distinct().all()
        sold_med_ids = [m[0] for m in sold_med_ids]
        
        slow_moving = Medicine.query.filter(
            ~Medicine.id.in_(sold_med_ids) if sold_med_ids else True,
            Medicine.quantity > 0
        ).order_by(Medicine.quantity.desc()).limit(20).all()
        
        return [{'id': m.id, 'name': m.name, 'stock': m.quantity} for m in slow_moving]

# إنشاء مثيل الذكاء الاصطناعي
pharmacy_ai = PharmacyAI()
forecaster = DemandForecaster()

# الصفحة الرئيسية
@app.route('/', methods=['GET', 'POST'])
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password_hash, password) and user.is_active:
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('اسم المستخدم أو كلمة المرور غير صحيحة', 'error')
    
    return render_template('login.html')

# تسجيل الدخول
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password_hash, password) and user.is_active:
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('اسم المستخدم أو كلمة المرور غير صحيحة', 'error')
    
    return render_template('login.html')

# تسجيل الخروج
@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

# لوحة التحكم الرئيسية
@app.route('/dashboard')
@login_required
def dashboard():
    # إحصائيات عامة
    total_medicines = Medicine.query.count()
    low_stock_medicines = Medicine.query.filter(Medicine.quantity <= Medicine.min_quantity).count()
    expired_medicines = Medicine.query.filter(Medicine.expiry_date <= date.today()).count()
    
    # مبيعات اليوم
    today = datetime.now().date()
    today_sales = Sale.query.filter(db.func.date(Sale.sale_date) == today).count()
    today_revenue = db.session.query(db.func.sum(Sale.final_amount)).filter(
        db.func.date(Sale.sale_date) == today
    ).scalar() or 0
    
    # الأدوية منتهية الصلاحية قريباً (خلال 30 يوم)
    expiring_soon = Medicine.query.filter(
        Medicine.expiry_date <= (date.today() + timedelta(days=30)),
        Medicine.expiry_date > date.today()
    ).count()
    
    stats = {
        'total_medicines': total_medicines,
        'low_stock': low_stock_medicines,
        'expired': expired_medicines,
        'expiring_soon': expiring_soon,
        'today_sales': today_sales,
        'today_revenue': today_revenue
    }
    
    return render_template('dashboard.html', stats=stats)

# إدارة الأدوية
@app.route('/medicines')
@login_required
def medicines():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    category = request.args.get('category', '')
    
    query = Medicine.query
    
    if search:
        query = query.filter(
            db.or_(
                Medicine.name.contains(search),
                Medicine.generic_name.contains(search),
                Medicine.manufacturer.contains(search)
            )
        )
    
    if category:
        query = query.filter(Medicine.category == category)
    
    medicines = query.paginate(
        page=page, per_page=20, error_out=False
    )
    
    # الفئات المتاحة
    categories = db.session.query(Medicine.category).distinct().all()
    categories = [cat[0] for cat in categories if cat[0]]
    
    return render_template('medicines.html', medicines=medicines, categories=categories)

# إضافة دواء جديد
@app.route('/medicines/add', methods=['GET', 'POST'])
@login_required
def add_medicine():
    if current_user.role not in ['pharmacist', 'employee']:
        flash('ليس لديك صلاحية لإضافة الأدوية', 'error')
        return redirect(url_for('medicines'))
    
    if request.method == 'POST':
        medicine = Medicine(
            name=request.form['name'],
            generic_name=request.form['generic_name'],
            manufacturer=request.form['manufacturer'],
            category=request.form['category'],
            description=request.form['description'],
            price=float(request.form['price']),
            quantity=int(request.form['quantity']),
            min_quantity=int(request.form['min_quantity']),
            expiry_date=datetime.strptime(request.form['expiry_date'], '%Y-%m-%d').date(),
            batch_number=request.form['batch_number'],
            requires_prescription=bool(request.form.get('requires_prescription'))
        )
        
        db.session.add(medicine)
        db.session.commit()
        
        flash('تم إضافة الدواء بنجاح', 'success')
        return redirect(url_for('medicines'))
    
    return render_template('add_medicine.html')

# تحديث دواء
@app.route('/medicines/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_medicine(id):
    if current_user.role not in ['pharmacist', 'employee']:
        flash('ليس لديك صلاحية لتعديل الأدوية', 'error')
        return redirect(url_for('medicines'))
    
    medicine = Medicine.query.get_or_404(id)
    
    if request.method == 'POST':
        medicine.name = request.form['name']
        medicine.generic_name = request.form['generic_name']
        medicine.manufacturer = request.form['manufacturer']
        medicine.category = request.form['category']
        medicine.description = request.form['description']
        medicine.price = float(request.form['price'])
        medicine.quantity = int(request.form['quantity'])
        medicine.min_quantity = int(request.form['min_quantity'])
        medicine.expiry_date = datetime.strptime(request.form['expiry_date'], '%Y-%m-%d').date()
        medicine.batch_number = request.form['batch_number']
        medicine.requires_prescription = bool(request.form.get('requires_prescription'))
        medicine.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        flash('تم تحديث الدواء بنجاح', 'success')
        return redirect(url_for('medicines'))
    
    return render_template('edit_medicine.html', medicine=medicine)

# حذف دواء
@app.route('/medicines/delete/<int:id>')
@login_required
def delete_medicine(id):
    if current_user.role != 'pharmacist':
        flash('ليس لديك صلاحية لحذف الأدوية', 'error')
        return redirect(url_for('medicines'))
    
    medicine = Medicine.query.get_or_404(id)
    db.session.delete(medicine)
    db.session.commit()
    
    flash('تم حذف الدواء بنجاح', 'success')
    return redirect(url_for('medicines'))

# نقطة البيع
@app.route('/pos')
@login_required
def pos():
    if current_user.role == 'doctor':
        flash('ليس لديك صلاحية للوصول لنقطة البيع', 'error')
        return redirect(url_for('dashboard'))
    
    return render_template('pos.html')

# البحث عن الأدوية في نقطة البيع
@app.route('/api/medicines/search')
@login_required
def search_medicines():
    query = request.args.get('q', '')
    if len(query) < 2:
        return jsonify([])
    
    medicines = Medicine.query.filter(
        db.or_(
            Medicine.name.contains(query),
            Medicine.generic_name.contains(query)
        ),
        Medicine.quantity > 0
    ).limit(10).all()
    
    result = []
    for medicine in medicines:
        result.append({
            'id': medicine.id,
            'name': medicine.name,
            'price': medicine.price,
            'quantity': medicine.quantity,
            'requires_prescription': medicine.requires_prescription
        })
    
    return jsonify(result)

# إتمام البيع
@app.route('/api/sales/complete', methods=['POST'])
@login_required
def complete_sale():
    if current_user.role == 'doctor':
        return jsonify({'error': 'ليس لديك صلاحية للبيع'}), 403
    
    data = request.get_json()
    
    # إنشاء البيع
    sale = Sale(
        customer_name=data.get('customer_name', ''),
        customer_phone=data.get('customer_phone', ''),
        total_amount=data['total_amount'],
        discount=data.get('discount', 0),
        final_amount=data['final_amount'],
        payment_method=data.get('payment_method', 'cash'),
        prescription_id=data.get('prescription_id', ''),
        doctor_name=data.get('doctor_name', ''),
        sold_by=current_user.id
    )
    
    db.session.add(sale)
    db.session.flush()  # للحصول على ID البيع
    
    # إضافة عناصر البيع
    for item in data['items']:
        medicine = Medicine.query.get(item['medicine_id'])
        if medicine.quantity < item['quantity']:
            return jsonify({'error': f'الكمية المتاحة من {medicine.name} غير كافية'}), 400
        
        # تقليل الكمية من المخزون
        medicine.quantity -= item['quantity']
        
        # إضافة عنصر البيع
        sale_item = SaleItem(
            sale_id=sale.id,
            medicine_id=item['medicine_id'],
            quantity=item['quantity'],
            unit_price=item['unit_price'],
            total_price=item['total_price']
        )
        db.session.add(sale_item)
    
    db.session.commit()
    
    return jsonify({'success': True, 'sale_id': sale.id})

# التقارير
@app.route('/reports')
@login_required
def reports():
    return render_template('reports.html')

# تقرير المبيعات
@app.route('/reports/sales')
@login_required
def sales_report():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    query = Sale.query
    
    if start_date:
        query = query.filter(Sale.sale_date >= datetime.strptime(start_date, '%Y-%m-%d'))
    if end_date:
        query = query.filter(Sale.sale_date <= datetime.strptime(end_date, '%Y-%m-%d'))
    
    sales = query.order_by(Sale.sale_date.desc()).all()
    
    total_revenue = sum(sale.final_amount for sale in sales)
    total_sales = len(sales)
    
    return render_template('sales_report.html', 
                         sales=sales, 
                         total_revenue=total_revenue, 
                         total_sales=total_sales)

# تقرير المخزون
@app.route('/reports/inventory')
@login_required
def inventory_report():
    # الأدوية ناقصة المخزون
    low_stock = Medicine.query.filter(Medicine.quantity <= Medicine.min_quantity).all()
    
    # الأدوية منتهية الصلاحية
    expired = Medicine.query.filter(Medicine.expiry_date <= date.today()).all()
    
    # الأدوية التي ستنتهي صلاحيتها قريباً
    expiring_soon = Medicine.query.filter(
        Medicine.expiry_date <= (date.today() + timedelta(days=30)),
        Medicine.expiry_date > date.today()
    ).all()
    
    return render_template('inventory_report.html',
                         low_stock=low_stock,
                         expired=expired,
                         expiring_soon=expiring_soon)

# إدارة المستخدمين (للصيدلي فقط)
@app.route('/users')
@login_required
def users():
    if current_user.role != 'pharmacist':
        flash('ليس لديك صلاحية لإدارة المستخدمين', 'error')
        return redirect(url_for('dashboard'))
    
    users = User.query.all()
    return render_template('users.html', users=users)

# إضافة مستخدم جديد
@app.route('/users/add', methods=['GET', 'POST'])
@login_required
def add_user():
    if current_user.role != 'pharmacist':
        flash('ليس لديك صلاحية لإضافة المستخدمين', 'error')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        user = User(
            username=request.form['username'],
            email=request.form['email'],
            password_hash=generate_password_hash(request.form['password']),
            role=request.form['role'],
            full_name=request.form['full_name'],
            phone=request.form['phone']
        )
        
        db.session.add(user)
        db.session.commit()
        
        flash('تم إضافة المستخدم بنجاح', 'success')
        return redirect(url_for('users'))
    
    return render_template('add_user.html')

# مسارات الذكاء الاصطناعي
@app.route('/ai-assistant')
@login_required
def ai_assistant():
    # جلب آخر المحادثات
    recent_conversations = AIConversation.query.filter_by(user_id=current_user.id).order_by(
        AIConversation.created_at.desc()
    ).limit(10).all()
    
    # جلب آخر التقارير التلقائية
    recent_reports = AIReport.query.order_by(AIReport.created_at.desc()).limit(5).all()
    
    return render_template('ai_assistant.html', 
                         conversations=recent_conversations,
                         reports=recent_reports)

@app.route('/api/ai/chat', methods=['POST'])
@login_required
def ai_chat():
    data = request.get_json()
    message = data.get('message', '')
    
    if not message:
        return jsonify({'error': 'الرسالة فارغة'}), 400
    
    # معالجة الرسالة بواسطة الذكاء الاصطناعي
    ai_response = pharmacy_ai.process_message(message, current_user.id)
    
    # حفظ المحادثة في قاعدة البيانات
    conversation = AIConversation(
        user_id=current_user.id,
        message=message,
        response=ai_response['response'],
        action_taken=ai_response['action']
    )
    db.session.add(conversation)
    db.session.commit()
    
    return jsonify({
        'response': ai_response['response'],
        'action': ai_response['action'],
        'data': ai_response.get('data', {}),
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/ai/daily-report')
@login_required
def generate_daily_report():
    if current_user.role not in ['pharmacist', 'employee']:
        return jsonify({'error': 'ليس لديك صلاحية'}), 403
    
    # إنشاء التقرير اليومي
    report_content = pharmacy_ai.generate_daily_report()
    
    # حفظ التقرير
    today = date.today()
    existing_report = AIReport.query.filter_by(
        report_type='daily',
        report_date=today
    ).first()
    
    if existing_report:
        existing_report.content = report_content
        existing_report.created_at = datetime.utcnow()
    else:
        report = AIReport(
            report_type='daily',
            report_date=today,
            content=report_content
        )
        db.session.add(report)
    
    db.session.commit()
    
    return jsonify({
        'report': report_content,
        'date': today.isoformat()
    })

@app.route('/ai-reports')
@login_required
def ai_reports():
    # جلب جميع التقارير التلقائية
    reports = AIReport.query.order_by(AIReport.created_at.desc()).all()
    return render_template('ai_reports.html', reports=reports)

# API لإضافة دواء من خلال الذكاء الاصطناعي
@app.route('/api/medicines/add', methods=['POST'])
@login_required
def api_add_medicine():
    if current_user.role not in ['pharmacist', 'employee']:
        return jsonify({'error': 'ليس لديك صلاحية لإضافة الأدوية'}), 403
    
    data = request.get_json()
    
    try:
        # التحقق من البيانات المطلوبة
        if not data.get('name'):
            return jsonify({'error': 'اسم الدواء مطلوب'}), 400
        if not data.get('price') or float(data.get('price', 0)) <= 0:
            return jsonify({'error': 'السعر يجب أن يكون أكبر من صفر'}), 400
        if not data.get('quantity') or int(data.get('quantity', 0)) < 0:
            return jsonify({'error': 'الكمية يجب أن تكون صفر أو أكثر'}), 400
        if not data.get('expiry_date'):
            return jsonify({'error': 'تاريخ انتهاء الصلاحية مطلوب'}), 400
        
        # إنشاء الدواء
        medicine = Medicine(
            name=data['name'],
            generic_name=data.get('generic_name', ''),
            manufacturer=data.get('manufacturer', ''),
            category=data.get('category', ''),
            description=data.get('description', ''),
            price=float(data['price']),
            quantity=int(data['quantity']),
            min_quantity=int(data.get('min_quantity', 10)),
            expiry_date=datetime.strptime(data['expiry_date'], '%Y-%m-%d').date(),
            batch_number=data.get('batch_number', ''),
            requires_prescription=bool(data.get('requires_prescription', False))
        )
        
        db.session.add(medicine)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'تم إضافة الدواء "{medicine.name}" بنجاح',
            'medicine_id': medicine.id
        })
        
    except ValueError as e:
        return jsonify({'error': 'خطأ في تنسيق البيانات: ' + str(e)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'حدث خطأ أثناء إضافة الدواء: ' + str(e)}), 500

# ========== المسارات الجديدة للميزات الذكية ==========

# نظام التنبؤ بالاحتياجات
@app.route('/api/forecast/demand/<int:medicine_id>')
@login_required
def forecast_demand(medicine_id):
    """التنبؤ بالطلب على دواء معين"""
    forecast = forecaster.forecast_demand(medicine_id)
    if forecast:
        return jsonify(forecast)
    return jsonify({'error': 'الدواء غير موجود'}), 404

@app.route('/api/forecast/hot-selling')
@login_required
def get_hot_selling():
    """الأدوية الأكثر مبيعاً"""
    hot_selling = forecaster.get_hot_selling_medicines()
    return jsonify(hot_selling)

@app.route('/api/forecast/slow-moving')
@login_required
def get_slow_moving():
    """الأدوية بطيئة الحركة"""
    slow_moving = forecaster.get_slow_moving_medicines()
    return jsonify(slow_moving)

@app.route('/api/forecast/recommendations')
@login_required
def get_forecast_recommendations():
    """توصيات الشراء بناءً على التنبؤ"""
    recommendations = []
    
    # تحليل جميع الأدوية
    medicines = Medicine.query.filter(Medicine.quantity > 0).all()
    for medicine in medicines[:50]:  # تحليل أول 50 دواء
        forecast = forecaster.forecast_demand(medicine.id, days_ahead=30)
        if forecast and forecast['recommended_order'] > 0:
            recommendations.append({
                'medicine_id': medicine.id,
                'medicine_name': medicine.name,
                'current_stock': forecast['current_stock'],
                'predicted_demand': forecast['predicted_demand'],
                'recommended_order': forecast['recommended_order'],
                'confidence': forecast['confidence']
            })
    
    # ترتيب حسب الأولوية
    recommendations.sort(key=lambda x: x['recommended_order'], reverse=True)
    
    return jsonify(recommendations[:20])  # أفضل 20 توصية

# نظام الباكدجات الجاهزة
@app.route('/packages')
@login_required
def packages():
    """صفحة الباكدجات"""
    packages_list = TreatmentPackage.query.filter_by(is_active=True).all()
    return render_template('packages.html', packages=packages_list)

@app.route('/api/packages')
@login_required
def get_packages():
    """API للحصول على الباكدجات"""
    packages_list = TreatmentPackage.query.filter_by(is_active=True).all()
    result = []
    for pkg in packages_list:
        items = [{'medicine_name': item.medicine.name if item.medicine else 'غير محدد',
                  'quantity': item.quantity,
                  'role': item.role} for item in pkg.items]
        result.append({
            'id': pkg.id,
            'name': pkg.name,
            'description': pkg.description,
            'category': pkg.category,
            'price': pkg.price,
            'discount_percentage': pkg.discount_percentage,
            'items': items
        })
    return jsonify(result)

@app.route('/api/packages/<int:package_id>/add-to-cart', methods=['POST'])
@login_required
def add_package_to_cart(package_id):
    """إضافة باكدج إلى سلة الشراء"""
    package = TreatmentPackage.query.get_or_404(package_id)
    
    # إرجاع عناصر الباكدج
    items = []
    for item in package.items:
        if item.medicine:
            items.append({
                'medicine_id': item.medicine.id,
                'name': item.medicine.name,
                'quantity': item.quantity,
                'price': item.medicine.price,
                'total_price': item.medicine.price * item.quantity
            })
    
    return jsonify({
        'success': True,
        'package_name': package.name,
        'items': items,
        'total_price': package.price
    })

# نظام الروشتات
@app.route('/prescriptions')
@login_required
def prescriptions():
    """صفحة الروشتات"""
    prescriptions_list = Prescription.query.order_by(Prescription.created_at.desc()).limit(50).all()
    return render_template('prescriptions.html', prescriptions=prescriptions_list)

@app.route('/api/prescriptions/upload', methods=['POST'])
@login_required
def upload_prescription():
    """رفع صورة الروشتة"""
    if 'image' not in request.files:
        return jsonify({'error': 'لم يتم رفع صورة'}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'لم يتم اختيار ملف'}), 400
    
    # حفظ الملف (يمكن إضافة OCR هنا)
    filename = f"prescription_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
    filepath = os.path.join(app_path, 'uploads', 'prescriptions', filename)
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    file.save(filepath)
    
    # إنشاء سجل الروشتة
    prescription = Prescription(
        prescription_text="",  # سيتم ملؤه بعد OCR
        prescription_image=filename,
        status='pending'
    )
    db.session.add(prescription)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'prescription_id': prescription.id,
        'message': 'تم رفع الروشتة بنجاح. سيتم معالجتها قريباً.'
    })

# نظام متابعة المرضى
@app.route('/api/patients/follow-up', methods=['POST'])
@login_required
def schedule_follow_up():
    """جدولة متابعة مريض"""
    data = request.get_json()
    
    follow_up = PatientFollowUp(
        patient_id=data.get('patient_id'),
        sale_id=data.get('sale_id'),
        prescription_id=data.get('prescription_id'),
        follow_up_date=datetime.strptime(data['follow_up_date'], '%Y-%m-%d').date()
    )
    db.session.add(follow_up)
    db.session.commit()
    
    return jsonify({'success': True, 'follow_up_id': follow_up.id})

@app.route('/api/patients/follow-up/<int:follow_up_id>/update', methods=['POST'])
@login_required
def update_follow_up(follow_up_id):
    """تحديث حالة المتابعة"""
    data = request.get_json()
    follow_up = PatientFollowUp.query.get_or_404(follow_up_id)
    
    follow_up.improvement_status = data.get('status')
    follow_up.notes = data.get('notes')
    db.session.commit()
    
    return jsonify({'success': True})

# Dashboard الصوتي
@app.route('/api/dashboard/voice-summary')
@login_required
def voice_dashboard_summary():
    """ملخص صوتي للداشبورد"""
    today = date.today()
    
    # جمع البيانات
    today_sales = Sale.query.filter(db.func.date(Sale.sale_date) == today).all()
    today_revenue = sum(sale.final_amount for sale in today_sales)
    
    low_stock = Medicine.query.filter(Medicine.quantity <= Medicine.min_quantity).count()
    expiring_soon = Medicine.query.filter(
        Medicine.expiry_date <= (date.today() + timedelta(days=30)),
        Medicine.expiry_date > date.today()
    ).count()
    
    # حساب الخسارة من الأدوية المنتهية
    expired_meds = Medicine.query.filter(Medicine.expiry_date <= date.today()).all()
    expiry_loss = sum(med.price * med.quantity for med in expired_meds)
    
    # إنشاء النص الصوتي
    summary_text = f"""مبيعاتك النهارده {today_revenue:.0f} جنيه. 
    فيه {low_stock} صنف قرب يخلص. 
    عندك خسارة {expiry_loss:.0f} جنيه من الأدوية المنتهية الصلاحية.
    """
    
    # محاولة إنشاء ملف صوتي (اختياري)
    audio_url = None
    try:
        import pyttsx3
        engine = pyttsx3.init()
        audio_filename = f"voice_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp3"
        audio_path = os.path.join(app_path, 'static', 'audio', audio_filename)
        os.makedirs(os.path.dirname(audio_path), exist_ok=True)
        engine.save_to_file(summary_text, audio_path)
        engine.runAndWait()
        audio_url = f"/static/audio/{audio_filename}"
    except Exception as e:
        # إذا فشل، نرجع النص فقط
        pass
    
    return jsonify({
        'text': summary_text,
        'audio_url': audio_url,
        'data': {
            'revenue': today_revenue,
            'low_stock': low_stock,
            'expiring_soon': expiring_soon,
            'expiry_loss': expiry_loss
        }
    })

# تحسين AI Assistant لدعم الأسئلة الصيدلانية
@app.route('/api/ai/pharmacy-question', methods=['POST'])
@login_required
def pharmacy_question():
    """معالجة الأسئلة الصيدلانية المتقدمة"""
    data = request.get_json()
    message = data.get('message', '')
    
    if not message:
        return jsonify({'error': 'الرسالة فارغة'}), 400
    
    # معالجة السؤال
    ai_response = pharmacy_ai._handle_pharmacy_question(message, current_user.id)
    
    return jsonify({
        'response': ai_response['response'],
        'action': ai_response['action'],
        'data': ai_response.get('data', {})
    })

# نظام التقارير التلقائية
def generate_automatic_daily_report():
    """إنشاء تقرير يومي تلقائي"""
    try:
        with app.app_context():
            report_content = pharmacy_ai.generate_daily_report()
            
            today = date.today()
            existing_report = AIReport.query.filter_by(
                report_type='daily',
                report_date=today
            ).first()
            
            if existing_report:
                existing_report.content = report_content
                existing_report.created_at = datetime.utcnow()
            else:
                report = AIReport(
                    report_type='daily',
                    report_date=today,
                    content=report_content,
                    insights="تم إنشاء التقرير تلقائياً بواسطة الذكاء الاصطناعي"
                )
                db.session.add(report)
            
            db.session.commit()
            print(f"تم إنشاء التقرير اليومي التلقائي: {today}")
    except Exception as e:
        print(f"خطأ في إنشاء التقرير التلقائي: {e}")

def schedule_daily_reports():
    """جدولة التقارير اليومية"""
    schedule.every().day.at("08:00").do(generate_automatic_daily_report)
    schedule.every().day.at("18:00").do(generate_automatic_daily_report)
    
    def run_scheduler():
        while True:
            schedule.run_pending()
            time.sleep(60)  # فحص كل دقيقة
    
    # تشغيل المجدول في خيط منفصل
    scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
    scheduler_thread.start()

# إنشاء قاعدة البيانات والمستخدم الافتراضي
def create_default_data():
    db.create_all()
    
    # إنشاء مستخدم صيدلي افتراضي
    if not User.query.filter_by(username='admin').first():
        admin = User(
            username='admin',
            email='admin@pharmacy.com',
            password_hash=generate_password_hash('admin123'),
            role='pharmacist',
            full_name='مدير النظام',
            phone='01000000000'
        )
        db.session.add(admin)
        db.session.commit()
    
    # بدء نظام التقارير التلقائية
    schedule_daily_reports()

# إعدادات CORS لـ Tauri
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

if __name__ == '__main__':
    with app.app_context():
        create_default_data()
    # في وضع التطوير، استخدم debug=True
    # في الإنتاج، استخدم debug=False
    import os
    debug_mode = os.getenv('TAURI_DEV', 'false').lower() == 'true'
    app.run(debug=debug_mode, host='127.0.0.1', port=5000, use_reloader=False)
