from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from src.models.user import db

class Category(db.Model):
    """فئات المنتجات - المطاعم، الإلكترونيات، الأثاث، إلخ"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)  # اسم الفئة
    name_ar = db.Column(db.String(100), nullable=False)  # الاسم بالعربية
    description = db.Column(db.Text)  # وصف الفئة
    icon = db.Column(db.String(100))  # أيقونة الفئة
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # العلاقة مع المنتجات
    products = db.relationship('Product', backref='category', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'name_ar': self.name_ar,
            'description': self.description,
            'icon': self.icon,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'products_count': len(self.products)
        }

class Store(db.Model):
    """المتاجر والتجار"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)  # اسم المتجر
    owner_name = db.Column(db.String(100), nullable=False)  # اسم صاحب المتجر
    phone = db.Column(db.String(20), nullable=False)  # رقم الهاتف
    email = db.Column(db.String(120))  # البريد الإلكتروني
    address = db.Column(db.Text)  # العنوان
    city = db.Column(db.String(50))  # المدينة
    description = db.Column(db.Text)  # وصف المتجر
    logo = db.Column(db.String(200))  # شعار المتجر
    is_verified = db.Column(db.Boolean, default=False)  # متجر موثق؟
    is_active = db.Column(db.Boolean, default=True)
    rating = db.Column(db.Float, default=0.0)  # تقييم المتجر
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # العلاقة مع المنتجات
    products = db.relationship('Product', backref='store', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'owner_name': self.owner_name,
            'phone': self.phone,
            'email': self.email,
            'address': self.address,
            'city': self.city,
            'description': self.description,
            'logo': self.logo,
            'is_verified': self.is_verified,
            'is_active': self.is_active,
            'rating': self.rating,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'products_count': len(self.products)
        }

class Product(db.Model):
    """المنتجات"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)  # اسم المنتج
    description = db.Column(db.Text)  # وصف المنتج
    price = db.Column(db.Float, nullable=False)  # السعر
    original_price = db.Column(db.Float)  # السعر الأصلي (قبل الخصم)
    currency = db.Column(db.String(10), default='YER')  # العملة
    
    # الصور
    main_image = db.Column(db.String(200))  # الصورة الرئيسية
    images = db.Column(db.Text)  # صور إضافية (JSON array)
    
    # المخزون
    stock_quantity = db.Column(db.Integer, default=0)  # الكمية المتوفرة
    is_in_stock = db.Column(db.Boolean, default=True)  # متوفر؟
    
    # التصنيف والمتجر
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    store_id = db.Column(db.Integer, db.ForeignKey('store.id'), nullable=False)
    
    # معلومات إضافية
    brand = db.Column(db.String(100))  # الماركة
    model = db.Column(db.String(100))  # الموديل
    condition = db.Column(db.String(20), default='new')  # الحالة: new, used, refurbished
    
    # التقييم والمبيعات
    rating = db.Column(db.Float, default=0.0)
    reviews_count = db.Column(db.Integer, default=0)
    sales_count = db.Column(db.Integer, default=0)  # عدد المبيعات
    
    # الحالة
    is_featured = db.Column(db.Boolean, default=False)  # منتج مميز؟
    is_active = db.Column(db.Boolean, default=True)
    is_approved = db.Column(db.Boolean, default=False)  # موافق عليه من الإدارة؟
    
    # التواريخ
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'price': self.price,
            'original_price': self.original_price,
            'currency': self.currency,
            'main_image': self.main_image,
            'images': self.images,
            'stock_quantity': self.stock_quantity,
            'is_in_stock': self.is_in_stock,
            'category_id': self.category_id,
            'category_name': self.category.name_ar if self.category else None,
            'store_id': self.store_id,
            'store_name': self.store.name if self.store else None,
            'brand': self.brand,
            'model': self.model,
            'condition': self.condition,
            'rating': self.rating,
            'reviews_count': self.reviews_count,
            'sales_count': self.sales_count,
            'is_featured': self.is_featured,
            'is_active': self.is_active,
            'is_approved': self.is_approved,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

