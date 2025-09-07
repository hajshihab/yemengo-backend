from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from src.models.user import db

class Auction(db.Model):
    """المزادات"""
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)  # عنوان المزاد
    description = db.Column(db.Text)  # وصف المنتج المعروض
    
    # الصور
    main_image = db.Column(db.String(200))  # الصورة الرئيسية
    images = db.Column(db.Text)  # صور إضافية (JSON array)
    
    # معلومات المزاد
    starting_price = db.Column(db.Float, nullable=False)  # السعر الابتدائي
    current_price = db.Column(db.Float, nullable=False)  # السعر الحالي
    reserve_price = db.Column(db.Float)  # السعر المحجوز (الحد الأدنى للبيع)
    bid_increment = db.Column(db.Float, default=10.0)  # زيادة المزايدة
    currency = db.Column(db.String(10), default='YER')
    
    # التوقيت
    start_time = db.Column(db.DateTime, nullable=False)  # بداية المزاد
    end_time = db.Column(db.DateTime, nullable=False)  # نهاية المزاد
    
    # البائع
    seller_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    seller_name = db.Column(db.String(100))  # اسم البائع للعرض
    seller_phone = db.Column(db.String(20))  # رقم هاتف البائع
    
    # الفئة
    category = db.Column(db.String(50))  # سيارات، لوحات، إلكترونيات، إلخ
    
    # معلومات المنتج (للسيارات مثلاً)
    brand = db.Column(db.String(100))  # الماركة
    model = db.Column(db.String(100))  # الموديل
    year = db.Column(db.Integer)  # سنة الصنع
    condition = db.Column(db.String(50))  # الحالة
    location = db.Column(db.String(100))  # الموقع
    
    # الحالة
    status = db.Column(db.String(20), default='pending')  # pending, active, ended, cancelled
    is_approved = db.Column(db.Boolean, default=False)  # موافق عليه من الإدارة؟
    
    # الإحصائيات
    bids_count = db.Column(db.Integer, default=0)  # عدد المزايدات
    watchers_count = db.Column(db.Integer, default=0)  # عدد المتابعين
    
    # الفائز
    winner_id = db.Column(db.Integer, db.ForeignKey('user.id'))  # الفائز بالمزاد
    winning_bid_id = db.Column(db.Integer, db.ForeignKey('bid.id'))  # المزايدة الفائزة
    
    # التواريخ
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # العلاقات
    bids = db.relationship('Bid', backref='auction', lazy=True, order_by='Bid.amount.desc()', foreign_keys='Bid.auction_id')
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'main_image': self.main_image,
            'images': self.images,
            'starting_price': self.starting_price,
            'current_price': self.current_price,
            'reserve_price': self.reserve_price,
            'bid_increment': self.bid_increment,
            'currency': self.currency,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'seller_id': self.seller_id,
            'seller_name': self.seller_name,
            'seller_phone': self.seller_phone,
            'category': self.category,
            'brand': self.brand,
            'model': self.model,
            'year': self.year,
            'condition': self.condition,
            'location': self.location,
            'status': self.status,
            'is_approved': self.is_approved,
            'bids_count': self.bids_count,
            'watchers_count': self.watchers_count,
            'winner_id': self.winner_id,
            'winning_bid_id': self.winning_bid_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'time_remaining': self.get_time_remaining(),
            'is_active': self.is_auction_active()
        }
    
    def get_time_remaining(self):
        """حساب الوقت المتبقي للمزاد"""
        if self.end_time and datetime.utcnow() < self.end_time:
            remaining = self.end_time - datetime.utcnow()
            return {
                'days': remaining.days,
                'hours': remaining.seconds // 3600,
                'minutes': (remaining.seconds % 3600) // 60,
                'seconds': remaining.seconds % 60,
                'total_seconds': remaining.total_seconds()
            }
        return None
    
    def is_auction_active(self):
        """هل المزاد نشط الآن؟"""
        now = datetime.utcnow()
        return (self.status == 'active' and 
                self.start_time <= now <= self.end_time)

class Bid(db.Model):
    """المزايدات"""
    id = db.Column(db.Integer, primary_key=True)
    auction_id = db.Column(db.Integer, db.ForeignKey('auction.id'), nullable=False)
    bidder_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)  # مبلغ المزايدة
    currency = db.Column(db.String(10), default='YER')
    
    # معلومات المزايد (للعرض)
    bidder_name = db.Column(db.String(100))  # اسم مستعار أو حقيقي
    bidder_phone = db.Column(db.String(20))  # رقم الهاتف
    
    # الحالة
    is_valid = db.Column(db.Boolean, default=True)  # مزايدة صحيحة؟
    is_winning = db.Column(db.Boolean, default=False)  # المزايدة الفائزة حالياً؟
    
    # التوقيت
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'auction_id': self.auction_id,
            'bidder_id': self.bidder_id,
            'amount': self.amount,
            'currency': self.currency,
            'bidder_name': self.bidder_name,
            'bidder_phone': self.bidder_phone,
            'is_valid': self.is_valid,
            'is_winning': self.is_winning,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

