from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from src.models.user import db

class Order(db.Model):
    """الطلبات"""
    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(20), unique=True, nullable=False)  # رقم الطلب
    
    # العميل
    customer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    customer_name = db.Column(db.String(100), nullable=False)
    customer_phone = db.Column(db.String(20), nullable=False)
    customer_email = db.Column(db.String(120))
    
    # عنوان التوصيل
    delivery_address = db.Column(db.Text, nullable=False)
    delivery_city = db.Column(db.String(50), nullable=False)
    delivery_area = db.Column(db.String(100))  # المنطقة/الحي
    delivery_notes = db.Column(db.Text)  # ملاحظات التوصيل
    
    # المبالغ
    subtotal = db.Column(db.Float, nullable=False)  # المجموع الفرعي
    delivery_fee = db.Column(db.Float, default=0.0)  # رسوم التوصيل
    tax_amount = db.Column(db.Float, default=0.0)  # الضرائب
    discount_amount = db.Column(db.Float, default=0.0)  # الخصم
    total_amount = db.Column(db.Float, nullable=False)  # المجموع الكلي
    currency = db.Column(db.String(10), default='YER')
    
    # طريقة الدفع
    payment_method = db.Column(db.String(20), nullable=False)  # cash, card, bank_transfer, wallet
    payment_status = db.Column(db.String(20), default='pending')  # pending, paid, failed, refunded
    payment_reference = db.Column(db.String(100))  # مرجع الدفع
    
    # حالة الطلب
    status = db.Column(db.String(20), default='pending')  # pending, confirmed, preparing, ready, out_for_delivery, delivered, cancelled
    
    # التوصيل
    delivery_type = db.Column(db.String(20), default='standard')  # standard, express, scheduled
    estimated_delivery = db.Column(db.DateTime)  # الوقت المتوقع للتوصيل
    actual_delivery = db.Column(db.DateTime)  # الوقت الفعلي للتوصيل
    delivery_driver_id = db.Column(db.Integer, db.ForeignKey('delivery_driver.id'))
    
    # ملاحظات
    customer_notes = db.Column(db.Text)  # ملاحظات العميل
    admin_notes = db.Column(db.Text)  # ملاحظات الإدارة
    
    # التواريخ
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # العلاقات
    items = db.relationship('OrderItem', backref='order', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'order_number': self.order_number,
            'customer_id': self.customer_id,
            'customer_name': self.customer_name,
            'customer_phone': self.customer_phone,
            'customer_email': self.customer_email,
            'delivery_address': self.delivery_address,
            'delivery_city': self.delivery_city,
            'delivery_area': self.delivery_area,
            'delivery_notes': self.delivery_notes,
            'subtotal': self.subtotal,
            'delivery_fee': self.delivery_fee,
            'tax_amount': self.tax_amount,
            'discount_amount': self.discount_amount,
            'total_amount': self.total_amount,
            'currency': self.currency,
            'payment_method': self.payment_method,
            'payment_status': self.payment_status,
            'payment_reference': self.payment_reference,
            'status': self.status,
            'delivery_type': self.delivery_type,
            'estimated_delivery': self.estimated_delivery.isoformat() if self.estimated_delivery else None,
            'actual_delivery': self.actual_delivery.isoformat() if self.actual_delivery else None,
            'delivery_driver_id': self.delivery_driver_id,
            'customer_notes': self.customer_notes,
            'admin_notes': self.admin_notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'items': [item.to_dict() for item in self.items]
        }

class OrderItem(db.Model):
    """عناصر الطلب"""
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    
    # معلومات المنتج (نسخة للحفظ)
    product_name = db.Column(db.String(200), nullable=False)
    product_price = db.Column(db.Float, nullable=False)
    product_image = db.Column(db.String(200))
    
    # الكمية والسعر
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Float, nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    
    # ملاحظات خاصة بالمنتج
    notes = db.Column(db.Text)
    
    def to_dict(self):
        return {
            'id': self.id,
            'order_id': self.order_id,
            'product_id': self.product_id,
            'product_name': self.product_name,
            'product_price': self.product_price,
            'product_image': self.product_image,
            'quantity': self.quantity,
            'unit_price': self.unit_price,
            'total_price': self.total_price,
            'notes': self.notes
        }

class DeliveryDriver(db.Model):
    """سائقي التوصيل"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False, unique=True)
    email = db.Column(db.String(120))
    
    # معلومات المركبة
    vehicle_type = db.Column(db.String(50))  # motorcycle, car, bicycle
    vehicle_plate = db.Column(db.String(20))  # رقم اللوحة
    
    # المنطقة
    coverage_areas = db.Column(db.Text)  # المناطق التي يغطيها (JSON array)
    
    # الحالة
    is_active = db.Column(db.Boolean, default=True)
    is_available = db.Column(db.Boolean, default=True)  # متاح للتوصيل؟
    current_location = db.Column(db.String(200))  # الموقع الحالي
    
    # الإحصائيات
    total_deliveries = db.Column(db.Integer, default=0)
    rating = db.Column(db.Float, default=0.0)
    
    # التواريخ
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_active = db.Column(db.DateTime, default=datetime.utcnow)
    
    # العلاقات
    orders = db.relationship('Order', backref='delivery_driver', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'phone': self.phone,
            'email': self.email,
            'vehicle_type': self.vehicle_type,
            'vehicle_plate': self.vehicle_plate,
            'coverage_areas': self.coverage_areas,
            'is_active': self.is_active,
            'is_available': self.is_available,
            'current_location': self.current_location,
            'total_deliveries': self.total_deliveries,
            'rating': self.rating,
            'joined_at': self.joined_at.isoformat() if self.joined_at else None,
            'last_active': self.last_active.isoformat() if self.last_active else None
        }

