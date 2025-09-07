from src.main import app
from src.models.user import db, User
from src.models.product import Category, Store, Product
from src.models.auction import Auction, Bid
from src.models.order import Order, OrderItem, DeliveryDriver
from datetime import datetime, timedelta

with app.app_context():
    print("Adding sample data...")

    # Clear existing data (for testing)
    db.drop_all()
    db.create_all()

    # --- Users ---
    user1 = User(username='ali_ahmed', email='ali@example.com')
    user2 = User(username='fatima_saeed', email='fatima@example.com')
    user3 = User(username='ahmed_auction', email='ahmed.auction@example.com')
    db.session.add_all([user1, user2, user3])
    db.session.commit()
    print("Added users.")

    # --- Categories ---
    cat_food = Category(name='Food', name_ar='مطاعم وأطعمة', description='أشهى المأكولات والمشروبات', icon='food_icon.png')
    cat_electronics = Category(name='Electronics', name_ar='إلكترونيات', description='أحدث الأجهزة الإلكترونية', icon='electronics_icon.png')
    cat_fashion = Category(name='Fashion', name_ar='أزياء وملابس', description='أحدث صيحات الموضة', icon='fashion_icon.png')
    cat_furniture = Category(name='Furniture', name_ar='أثاث وديكور', description='أثاث منزلي ومكتبي', icon='furniture_icon.png')
    cat_cars = Category(name='Cars', name_ar='سيارات', description='سيارات جديدة ومستعملة', icon='cars_icon.png')
    db.session.add_all([cat_food, cat_electronics, cat_fashion, cat_furniture, cat_cars])
    db.session.commit()
    print("Added categories.")

    # --- Stores ---
    store1 = Store(name='مطعم الشيف', owner_name='محمد علي', phone='771234567', email='chef@example.com', address='شارع حدة', city='صنعاء', description='أفضل المأكولات اليمنية والعربية')
    store2 = Store(name='التقنية الحديثة', owner_name='سعيد عبدالله', phone='777654321', email='tech@example.com', address='شارع الزبيري', city='صنعاء', description='متجر متخصص في الإلكترونيات والهواتف')
    store3 = Store(name='أزياء الأناقة', owner_name='ليلى أحمد', phone='733112233', email='fashion@example.com', address='شارع تعز', city='عدن', description='ملابس عصرية للرجال والنساء')
    db.session.add_all([store1, store2, store3])
    db.session.commit()
    print("Added stores.")

    # --- Products ---
    prod1 = Product(name='وجبة مندي دجاج', description='مندي دجاج مع الأرز البسمتي والسلطة', price=2500, category=cat_food, store=store1, main_image='mandi.jpg', stock_quantity=100)
    prod2 = Product(name='هاتف ذكي سامسونج', description='أحدث هواتف سامسونج، 128 جيجا، كاميرا 108 ميجا بكسل', price=150000, category=cat_electronics, store=store2, main_image='samsung.jpg', stock_quantity=50)
    prod3 = Product(name='فستان سهرة نسائي', description='فستان سهرة أنيق بتصميم فريد', price=15000, category=cat_fashion, store=store3, main_image='dress.jpg', stock_quantity=20)
    prod4 = Product(name='طقم كنب فاخر', description='طقم كنب لغرفة المعيشة، 7 مقاعد، قماش مخملي', price=250000, category=cat_furniture, store=store1, main_image='sofa.jpg', stock_quantity=5)
    db.session.add_all([prod1, prod2, prod3, prod4])
    db.session.commit()
    print("Added products.")

    # --- Auctions ---
    # Ensure seller_id exists (user3)
    auction1 = Auction(
        title='سيارة تويوتا كامري 2020',
        description='سيارة بحالة ممتازة، لون أبيض، ماشية 50 ألف كم',
        starting_price=5000000,
        current_price=5000000,
        start_time=datetime.utcnow() - timedelta(hours=1),
        end_time=datetime.utcnow() + timedelta(days=7),
        seller_id=user3.id,
        seller_name=user3.username,
        seller_phone='770123456',
        category='سيارات',
        main_image='camry.jpg'
    )
    auction2 = Auction(
        title='لوحة فنية نادرة',
        description='لوحة زيتية للفنان اليمني الشهير، مقاس 100x70 سم',
        starting_price=100000,
        current_price=100000,
        start_time=datetime.utcnow() - timedelta(minutes=30),
        end_time=datetime.utcnow() + timedelta(hours=24),
        seller_id=user3.id,
        seller_name=user3.username,
        seller_phone='770123456',
        category='لوحات فنية',
        main_image='painting.jpg'
    )
    db.session.add_all([auction1, auction2])
    db.session.commit()
    print("Added auctions.")

    # --- Bids (for auction1) ---
    bid1 = Bid(auction=auction1, bidder_id=user1.id, amount=5100000, bidder_name=user1.username)
    bid2 = Bid(auction=auction1, bidder_id=user2.id, amount=5200000, bidder_name=user2.username)

    db.session.add_all([bid1, bid2])
    db.session.commit()
    print("Added bids.")

    # Update auction current price after bids
    auction1.current_price = bid2.amount
    auction1.bids_count = 2
    db.session.commit()

    print("Sample data added successfully!")


