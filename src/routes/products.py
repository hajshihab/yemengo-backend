from flask import Blueprint, jsonify, request
from src.models.user import db
from src.models.product import Category, Store, Product

products_bp = Blueprint('products', __name__)

# ===== مسارات الفئات =====

@products_bp.route('/categories', methods=['GET'])
def get_categories():
    """الحصول على جميع فئات المنتجات"""
    categories = Category.query.filter_by(is_active=True).all()
    return jsonify([category.to_dict() for category in categories])

@products_bp.route('/categories', methods=['POST'])
def create_category():
    """إنشاء فئة جديدة"""
    data = request.json
    category = Category(
        name=data['name'],
        name_ar=data['name_ar'],
        description=data.get('description'),
        icon=data.get('icon')
    )
    db.session.add(category)
    db.session.commit()
    return jsonify(category.to_dict()), 201

# ===== مسارات المتاجر =====

@products_bp.route('/stores', methods=['GET'])
def get_stores():
    """الحصول على جميع المتاجر"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    city = request.args.get('city')
    
    query = Store.query.filter_by(is_active=True)
    if city:
        query = query.filter_by(city=city)
    
    stores = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'stores': [store.to_dict() for store in stores.items],
        'total': stores.total,
        'pages': stores.pages,
        'current_page': page
    })

@products_bp.route('/stores', methods=['POST'])
def create_store():
    """تسجيل متجر جديد"""
    data = request.json
    store = Store(
        name=data['name'],
        owner_name=data['owner_name'],
        phone=data['phone'],
        email=data.get('email'),
        address=data.get('address'),
        city=data.get('city'),
        description=data.get('description')
    )
    db.session.add(store)
    db.session.commit()
    return jsonify(store.to_dict()), 201

@products_bp.route('/stores/<int:store_id>', methods=['GET'])
def get_store(store_id):
    """الحصول على تفاصيل متجر محدد"""
    store = Store.query.get_or_404(store_id)
    return jsonify(store.to_dict())

# ===== مسارات المنتجات =====

@products_bp.route('/products', methods=['GET'])
def get_products():
    """الحصول على المنتجات مع إمكانية البحث والتصفية"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    category_id = request.args.get('category_id', type=int)
    store_id = request.args.get('store_id', type=int)
    search = request.args.get('search')
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    sort_by = request.args.get('sort_by', 'created_at')  # created_at, price, rating, sales
    
    query = Product.query.filter_by(is_active=True, is_approved=True)
    
    # التصفية
    if category_id:
        query = query.filter_by(category_id=category_id)
    if store_id:
        query = query.filter_by(store_id=store_id)
    if search:
        query = query.filter(Product.name.contains(search))
    if min_price:
        query = query.filter(Product.price >= min_price)
    if max_price:
        query = query.filter(Product.price <= max_price)
    
    # الترتيب
    if sort_by == 'price':
        query = query.order_by(Product.price)
    elif sort_by == 'rating':
        query = query.order_by(Product.rating.desc())
    elif sort_by == 'sales':
        query = query.order_by(Product.sales_count.desc())
    else:
        query = query.order_by(Product.created_at.desc())
    
    products = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'products': [product.to_dict() for product in products.items],
        'total': products.total,
        'pages': products.pages,
        'current_page': page
    })

@products_bp.route('/products', methods=['POST'])
def create_product():
    """إضافة منتج جديد"""
    data = request.json
    product = Product(
        name=data['name'],
        description=data.get('description'),
        price=data['price'],
        original_price=data.get('original_price'),
        category_id=data['category_id'],
        store_id=data['store_id'],
        brand=data.get('brand'),
        model=data.get('model'),
        condition=data.get('condition', 'new'),
        stock_quantity=data.get('stock_quantity', 0),
        main_image=data.get('main_image'),
        images=data.get('images')
    )
    db.session.add(product)
    db.session.commit()
    return jsonify(product.to_dict()), 201

@products_bp.route('/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    """الحصول على تفاصيل منتج محدد"""
    product = Product.query.get_or_404(product_id)
    return jsonify(product.to_dict())

@products_bp.route('/products/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    """تحديث منتج"""
    product = Product.query.get_or_404(product_id)
    data = request.json
    
    # تحديث الحقول
    for field in ['name', 'description', 'price', 'original_price', 'brand', 'model', 
                  'condition', 'stock_quantity', 'main_image', 'images']:
        if field in data:
            setattr(product, field, data[field])
    
    db.session.commit()
    return jsonify(product.to_dict())

@products_bp.route('/products/featured', methods=['GET'])
def get_featured_products():
    """الحصول على المنتجات المميزة"""
    products = Product.query.filter_by(
        is_active=True, 
        is_approved=True, 
        is_featured=True
    ).limit(10).all()
    
    return jsonify([product.to_dict() for product in products])

@products_bp.route('/products/search', methods=['GET'])
def search_products():
    """البحث في المنتجات"""
    query = request.args.get('q', '')
    category_id = request.args.get('category_id', type=int)
    
    if not query:
        return jsonify({'products': []})
    
    search_query = Product.query.filter_by(is_active=True, is_approved=True)
    search_query = search_query.filter(Product.name.contains(query))
    
    if category_id:
        search_query = search_query.filter_by(category_id=category_id)
    
    products = search_query.limit(20).all()
    return jsonify({'products': [product.to_dict() for product in products]})

# ===== مسارات إحصائيات سريعة =====

@products_bp.route('/stats', methods=['GET'])
def get_stats():
    """إحصائيات سريعة للموقع"""
    total_products = Product.query.filter_by(is_active=True, is_approved=True).count()
    total_stores = Store.query.filter_by(is_active=True).count()
    total_categories = Category.query.filter_by(is_active=True).count()
    
    return jsonify({
        'total_products': total_products,
        'total_stores': total_stores,
        'total_categories': total_categories
    })

