from flask import Blueprint, jsonify, request
from datetime import datetime, timedelta
from src.models.user import db
from src.models.auction import Auction, Bid

auctions_bp = Blueprint('auctions', __name__)

# ===== مسارات المزادات =====

@auctions_bp.route('/auctions', methods=['GET'])
def get_auctions():
    """الحصول على جميع المزادات"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    category = request.args.get('category')
    status = request.args.get('status', 'active')
    
    query = Auction.query.filter_by(is_approved=True)
    
    if category:
        query = query.filter_by(category=category)
    if status:
        query = query.filter_by(status=status)
    
    # ترتيب حسب نهاية المزاد (الأقرب أولاً)
    query = query.order_by(Auction.end_time.asc())
    
    auctions = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'auctions': [auction.to_dict() for auction in auctions.items],
        'total': auctions.total,
        'pages': auctions.pages,
        'current_page': page
    })

@auctions_bp.route('/auctions', methods=['POST'])
def create_auction():
    """إنشاء مزاد جديد"""
    data = request.json
    
    # تحويل التواريخ
    start_time = datetime.fromisoformat(data['start_time'].replace('Z', '+00:00'))
    end_time = datetime.fromisoformat(data['end_time'].replace('Z', '+00:00'))
    
    auction = Auction(
        title=data['title'],
        description=data.get('description'),
        starting_price=data['starting_price'],
        current_price=data['starting_price'],
        reserve_price=data.get('reserve_price'),
        bid_increment=data.get('bid_increment', 10.0),
        start_time=start_time,
        end_time=end_time,
        seller_id=data['seller_id'],
        seller_name=data['seller_name'],
        seller_phone=data['seller_phone'],
        category=data['category'],
        brand=data.get('brand'),
        model=data.get('model'),
        year=data.get('year'),
        condition=data.get('condition'),
        location=data.get('location'),
        main_image=data.get('main_image'),
        images=data.get('images')
    )
    
    db.session.add(auction)
    db.session.commit()
    return jsonify(auction.to_dict()), 201

@auctions_bp.route('/auctions/<int:auction_id>', methods=['GET'])
def get_auction(auction_id):
    """الحصول على تفاصيل مزاد محدد"""
    auction = Auction.query.get_or_404(auction_id)
    return jsonify(auction.to_dict())

@auctions_bp.route('/auctions/active', methods=['GET'])
def get_active_auctions():
    """الحصول على المزادات النشطة حالياً"""
    now = datetime.utcnow()
    auctions = Auction.query.filter(
        Auction.status == 'active',
        Auction.start_time <= now,
        Auction.end_time > now,
        Auction.is_approved == True
    ).order_by(Auction.end_time.asc()).limit(10).all()
    
    return jsonify([auction.to_dict() for auction in auctions])

@auctions_bp.route('/auctions/ending-soon', methods=['GET'])
def get_ending_soon_auctions():
    """المزادات التي ستنتهي قريباً (خلال 24 ساعة)"""
    now = datetime.utcnow()
    tomorrow = now + timedelta(hours=24)
    
    auctions = Auction.query.filter(
        Auction.status == 'active',
        Auction.end_time > now,
        Auction.end_time <= tomorrow,
        Auction.is_approved == True
    ).order_by(Auction.end_time.asc()).all()
    
    return jsonify([auction.to_dict() for auction in auctions])

@auctions_bp.route('/auctions/categories', methods=['GET'])
def get_auction_categories():
    """الحصول على فئات المزادات المتاحة"""
    categories = db.session.query(Auction.category).filter(
        Auction.is_approved == True
    ).distinct().all()
    
    category_list = [cat[0] for cat in categories if cat[0]]
    return jsonify({'categories': category_list})

# ===== مسارات المزايدات =====

@auctions_bp.route('/auctions/<int:auction_id>/bids', methods=['GET'])
def get_auction_bids(auction_id):
    """الحصول على مزايدات مزاد محدد"""
    auction = Auction.query.get_or_404(auction_id)
    bids = Bid.query.filter_by(
        auction_id=auction_id, 
        is_valid=True
    ).order_by(Bid.amount.desc()).limit(50).all()
    
    return jsonify([bid.to_dict() for bid in bids])

@auctions_bp.route('/auctions/<int:auction_id>/bids', methods=['POST'])
def place_bid(auction_id):
    """وضع مزايدة جديدة"""
    auction = Auction.query.get_or_404(auction_id)
    data = request.json
    
    # التحقق من صحة المزاد
    if not auction.is_auction_active():
        return jsonify({'error': 'المزاد غير نشط حالياً'}), 400
    
    bid_amount = data['amount']
    
    # التحقق من أن المزايدة أعلى من السعر الحالي
    if bid_amount <= auction.current_price:
        return jsonify({'error': 'يجب أن تكون المزايدة أعلى من السعر الحالي'}), 400
    
    # التحقق من زيادة المزايدة المطلوبة
    if bid_amount < auction.current_price + auction.bid_increment:
        return jsonify({'error': f'الحد الأدنى للزيادة هو {auction.bid_increment}'}), 400
    
    # إنشاء المزايدة
    bid = Bid(
        auction_id=auction_id,
        bidder_id=data['bidder_id'],
        amount=bid_amount,
        bidder_name=data['bidder_name'],
        bidder_phone=data['bidder_phone']
    )
    
    # تحديث السعر الحالي للمزاد
    auction.current_price = bid_amount
    auction.bids_count += 1
    
    # إلغاء المزايدة الفائزة السابقة
    previous_winning_bid = Bid.query.filter_by(
        auction_id=auction_id, 
        is_winning=True
    ).first()
    if previous_winning_bid:
        previous_winning_bid.is_winning = False
    
    # تعيين المزايدة الجديدة كفائزة
    bid.is_winning = True
    
    db.session.add(bid)
    db.session.commit()
    
    return jsonify(bid.to_dict()), 201

@auctions_bp.route('/auctions/<int:auction_id>/current-bid', methods=['GET'])
def get_current_bid(auction_id):
    """الحصول على المزايدة الحالية الفائزة"""
    auction = Auction.query.get_or_404(auction_id)
    current_bid = Bid.query.filter_by(
        auction_id=auction_id, 
        is_winning=True,
        is_valid=True
    ).first()
    
    if current_bid:
        return jsonify(current_bid.to_dict())
    else:
        return jsonify({
            'auction_id': auction_id,
            'amount': auction.starting_price,
            'bidder_name': 'لا توجد مزايدات',
            'is_starting_price': True
        })

# ===== مسارات إدارية =====

@auctions_bp.route('/auctions/<int:auction_id>/approve', methods=['POST'])
def approve_auction(auction_id):
    """الموافقة على مزاد (للإدارة)"""
    auction = Auction.query.get_or_404(auction_id)
    auction.is_approved = True
    auction.status = 'active'
    db.session.commit()
    return jsonify(auction.to_dict())

@auctions_bp.route('/auctions/<int:auction_id>/end', methods=['POST'])
def end_auction(auction_id):
    """إنهاء مزاد يدوياً"""
    auction = Auction.query.get_or_404(auction_id)
    auction.status = 'ended'
    
    # تحديد الفائز
    winning_bid = Bid.query.filter_by(
        auction_id=auction_id, 
        is_winning=True,
        is_valid=True
    ).first()
    
    if winning_bid:
        auction.winner_id = winning_bid.bidder_id
        auction.winning_bid_id = winning_bid.id
    
    db.session.commit()
    return jsonify(auction.to_dict())

# ===== إحصائيات المزادات =====

@auctions_bp.route('/auctions/stats', methods=['GET'])
def get_auction_stats():
    """إحصائيات المزادات"""
    total_auctions = Auction.query.filter_by(is_approved=True).count()
    active_auctions = Auction.query.filter_by(status='active', is_approved=True).count()
    ended_auctions = Auction.query.filter_by(status='ended', is_approved=True).count()
    total_bids = Bid.query.filter_by(is_valid=True).count()
    
    return jsonify({
        'total_auctions': total_auctions,
        'active_auctions': active_auctions,
        'ended_auctions': ended_auctions,
        'total_bids': total_bids
    })

