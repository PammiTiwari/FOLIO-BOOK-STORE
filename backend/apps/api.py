import json, re, os
from functools import wraps
from datetime import datetime

from flask import current_app, request
from flask_restful import Resource, reqparse
from werkzeug.utils import secure_filename
from flask_jwt_extended import (
    create_access_token, jwt_required, get_jwt_identity,
)
from werkzeug.security import generate_password_hash, check_password_hash
from groq import Groq

from . import db
from .models import User, Book, CartItem, Order, OrderItem


# ─────────────────────────────────────────────
#  Role-based decorators
# ─────────────────────────────────────────────

def admin_required(fn):
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        user_id = json.loads(get_jwt_identity())
        user = User.query.get(user_id)
        if not user or user.role != 'admin':
            return {'error': 'Admin access required'}, 403
        return fn(*args, **kwargs)
    return wrapper


def user_required(fn):
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        user_id = json.loads(get_jwt_identity())
        user = User.query.get(user_id)
        if not user:
            return {'error': 'Authentication required'}, 401
        return fn(*args, **kwargs)
    return wrapper


# ─────────────────────────────────────────────
#  Auth resources
# ─────────────────────────────────────────────

class AuthLoginResource(Resource):
    def post(self):
        p = reqparse.RequestParser()
        p.add_argument('email',    required=True, location='json')
        p.add_argument('password', required=True, location='json')
        args = p.parse_args()

        user = User.query.filter_by(email=args.email).first()
        if not user or not check_password_hash(user.password_hash, args.password):
            return {'error': 'Wrong email or password'}, 401

        token = create_access_token(identity=json.dumps(user.id))
        return {'user': user.to_dict(), 'token': token}, 200


class AuthRegisterResource(Resource):
    def post(self):
        p = reqparse.RequestParser()
        p.add_argument('name',     required=True, location='json')
        p.add_argument('email',    required=True, location='json')
        p.add_argument('password', required=True, location='json')
        args = p.parse_args()

        if User.query.filter_by(email=args.email).first():
            return {'error': 'Email already taken'}, 409

        user = User(
            name=args.name,
            email=args.email,
            password_hash=generate_password_hash(args.password),
        )
        db.session.add(user)
        db.session.commit()

        try:
            from .tasks import send_welcome_email
            send_welcome_email.delay(user.email, user.name)
        except Exception:
            pass

        token = create_access_token(identity=json.dumps(user.id))
        return {'user': user.to_dict(), 'token': token}, 201


class AuthMeResource(Resource):
    @jwt_required()
    def get(self):
        user_id = json.loads(get_jwt_identity())
        user = User.query.get(user_id)
        if not user:
            return {'error': 'User not found'}, 404
        return user.to_dict(), 200


# ─────────────────────────────────────────────
#  Book resources
# ─────────────────────────────────────────────

class BooksResource(Resource):
    def get(self):
        p = reqparse.RequestParser()
        p.add_argument('category', location='args', default=None)
        p.add_argument('search',   location='args', default=None)
        p.add_argument('sort',     location='args', default='popular')
        args = p.parse_args()

        q = Book.query

        if args.category and args.category != 'All':
            q = q.filter_by(category=args.category)

        if args.search:
            term = f'%{args.search}%'
            q = q.filter(
                db.or_(Book.title.ilike(term), Book.author.ilike(term),
                       Book.tags.ilike(term))
            )

        if   args.sort == 'price_asc':  q = q.order_by(Book.price.asc())
        elif args.sort == 'price_desc': q = q.order_by(Book.price.desc())
        elif args.sort == 'rating':     q = q.order_by(Book.rating.desc())
        else:                           q = q.order_by(Book.reviews.desc())

        books = q.all()
        cats  = [c[0] for c in db.session.query(Book.category).distinct().all() if c[0]]
        return {
            'books':      [b.to_dict() for b in books],
            'total':      len(books),
            'categories': ['All'] + sorted(cats),
        }, 200


class FeaturedBooksResource(Resource):
    def get(self):
        books = Book.query.filter(Book.rating >= 4.5) \
                          .order_by(Book.rating.desc()).limit(6).all()
        return [b.to_dict() for b in books], 200


class BookResource(Resource):
    def get(self, book_id):
        book = Book.query.get_or_404(book_id)
        related = Book.query.filter(
            Book.id != book_id,
            Book.category == book.category,
        ).limit(4).all()
        data = book.to_dict()
        data['related'] = [b.to_dict() for b in related]
        return data, 200


# ─────────────────────────────────────────────
#  Cart resources
# ─────────────────────────────────────────────

class CartResource(Resource):
    @user_required
    def get(self):
        user_id = json.loads(get_jwt_identity())
        items = CartItem.query.filter_by(user_id=user_id).all()
        return [i.to_dict() for i in items], 200

    @user_required
    def post(self):
        p = reqparse.RequestParser()
        p.add_argument('book_id',  type=int, required=True, location='json')
        p.add_argument('quantity', type=int, default=1,     location='json')
        args = p.parse_args()

        user_id = json.loads(get_jwt_identity())
        book    = Book.query.get(args.book_id)
        if not book:
            return {'error': 'Book not found'}, 404
        if book.stock < 1:
            return {'error': 'This book is out of stock'}, 400

        existing = CartItem.query.filter_by(
            user_id=user_id, book_id=args.book_id
        ).first()

        if existing:
            new_qty = existing.quantity + args.quantity
            if new_qty > book.stock:
                return {'error': f'Only {book.stock} copies available'}, 400
            existing.quantity = new_qty
        else:
            if args.quantity > book.stock:
                return {'error': f'Only {book.stock} copies available'}, 400
            db.session.add(CartItem(
                user_id=user_id,
                book_id=args.book_id,
                quantity=args.quantity,
            ))

        db.session.commit()
        items = CartItem.query.filter_by(user_id=user_id).all()
        return [i.to_dict() for i in items], 201


class CartItemResource(Resource):
    @user_required
    def put(self, item_id):
        p = reqparse.RequestParser()
        p.add_argument('quantity', type=int, required=True, location='json')
        args = p.parse_args()

        user_id = json.loads(get_jwt_identity())
        item = CartItem.query.filter_by(id=item_id, user_id=user_id).first()
        if not item:
            return {'error': 'Item not found'}, 404

        if args.quantity < 1:
            db.session.delete(item)
        else:
            if args.quantity > item.book.stock:
                return {'error': f'Only {item.book.stock} copies available'}, 400
            item.quantity = args.quantity
        db.session.commit()
        return {'message': 'Updated'}, 200

    @user_required
    def delete(self, item_id):
        user_id = json.loads(get_jwt_identity())
        item = CartItem.query.filter_by(id=item_id, user_id=user_id).first()
        if not item:
            return {'error': 'Item not found'}, 404
        db.session.delete(item)
        db.session.commit()
        return {'message': 'Removed'}, 200


# ─────────────────────────────────────────────
#  Order resources
# ─────────────────────────────────────────────

class OrdersResource(Resource):
    @user_required
    def get(self):
        user_id = json.loads(get_jwt_identity())
        orders  = Order.query.filter_by(user_id=user_id) \
                             .order_by(Order.created_at.desc()).all()
        return [o.to_dict() for o in orders], 200

    @user_required
    def post(self):
        user_id    = json.loads(get_jwt_identity())
        cart_items = CartItem.query.filter_by(user_id=user_id).all()

        if not cart_items:
            return {'error': 'Cart is empty'}, 400

        # Check stock for all items before proceeding
        for item in cart_items:
            if item.book.stock < item.quantity:
                avail = item.book.stock
                if avail == 0:
                    return {'error': f'"{item.book.title}" is out of stock'}, 400
                return {'error': f'Only {avail} cop{"y" if avail == 1 else "ies"} of "{item.book.title}" available'}, 400

        total = sum(item.book.price * item.quantity for item in cart_items)
        order = Order(user_id=user_id, total=round(total, 2))
        db.session.add(order)
        db.session.flush()          # get order.id before commit

        for item in cart_items:
            db.session.add(OrderItem(
                order_id=order.id,
                book_id=item.book_id,
                quantity=item.quantity,
                price_at_purchase=item.book.price,
            ))
            item.book.stock -= item.quantity   # decrement stock
            db.session.delete(item)

        db.session.commit()

        user = User.query.get(user_id)
        try:
            from .tasks import send_order_confirmation
            send_order_confirmation.delay(user.email, user.name, order.id, total)
        except Exception:
            pass

        return order.to_dict(), 201


# ─────────────────────────────────────────────
#  AI resources
# ─────────────────────────────────────────────

def _groq():
    return Groq(api_key=current_app.config['GROQ_API_KEY'])


class AIImageSearchResource(Resource):
    @user_required
    def post(self):
        p = reqparse.RequestParser()
        p.add_argument('imageBase64', required=True, location='json')
        p.add_argument('mimeType',    default='image/jpeg', location='json')
        args = p.parse_args()

        try:
            resp = _groq().chat.completions.create(
                model='meta-llama/llama-4-scout-17b-16e-instruct',
                messages=[{
                    'role': 'user',
                    'content': [
                        {
                            'type': 'text',
                            'text': (
                                'Analyze this image carefully.\n'
                                'If it is a book cover: extract the exact title, author, write a 2-3 sentence description of what the book is about, '
                                'identify genre, approximate publication year.\n'
                                'If it is NOT a book cover: describe what you see, suggest related book genres and themes.\n'
                                'Respond ONLY with this exact JSON structure (no extra text):\n'
                                '{"isBookCover":true,"detectedBook":{"title":"exact title","author":"author name",'
                                '"description":"2-3 sentence description of the book","genre":"main genre","year":"year"},'
                                '"themes":["theme1","theme2"],"genres":["genre1","genre2"],'
                                '"searchKeywords":["keyword1","keyword2","keyword3"],'
                                '"aiMessage":"friendly 1-2 sentence message about what you found"}'
                            ),
                        },
                        {
                            'type': 'image_url',
                            'image_url': {'url': f'data:{args.mimeType};base64,{args.imageBase64}'},
                        },
                    ],
                }],
                max_tokens=600,
            )
            content = resp.choices[0].message.content
            m       = re.search(r'\{[\s\S]*\}', content)
            parsed  = json.loads(m.group() if m else content)
        except Exception as e:
            return {'error': str(e)}, 500

        # Match books from DB — exact title match first
        matched      = []
        exact_match  = False
        detected_title = parsed.get('detectedBook', {}).get('title', '')

        if parsed.get('isBookCover') and detected_title:
            title_q = f'%{detected_title}%'
            exact_books = Book.query.filter(Book.title.ilike(title_q)).all()
            if exact_books:
                exact_match = True
                matched = exact_books

        # Fill up with keyword matches
        if len(matched) < 4:
            keywords = (parsed.get('searchKeywords', []) +
                        parsed.get('genres', []) +
                        parsed.get('themes', []))
            for kw in keywords:
                extra = Book.query.filter(
                    db.or_(
                        Book.title.ilike(f'%{kw}%'),
                        Book.category.ilike(f'%{kw}%'),
                        Book.tags.ilike(f'%{kw}%'),
                    )
                ).all()
                for b in extra:
                    if b not in matched:
                        matched.append(b)

        if not matched:
            matched = Book.query.order_by(Book.rating.desc()).limit(6).all()

        return {
            'analysis':    parsed,
            'exactMatch':  exact_match,
            'books':       [b.to_dict() for b in matched[:6]],
        }, 200


class AIRecommendResource(Resource):
    @user_required
    def post(self):
        p = reqparse.RequestParser()
        p.add_argument('prompt', required=True, location='json')
        args = p.parse_args()

        all_books = Book.query.all()
        catalog   = '\n'.join(
            f'ID:{b.id} | "{b.title}" by {b.author} | {b.category}'
            for b in all_books
        )

        try:
            resp = _groq().chat.completions.create(
                messages=[
                    {
                        'role': 'system',
                        'content': (
                            f'You are a book recommendation AI for Folio bookstore.\n'
                            f'Catalog:\n{catalog}\n'
                            'Respond ONLY with JSON: '
                            '{"bookIds":[list of up to 4 IDs],"message":"friendly message"}'
                        ),
                    },
                    {'role': 'user', 'content': args.prompt},
                ],
                model='llama-3.1-8b-instant',
                max_tokens=300,
            )
            content = resp.choices[0].message.content
            m       = re.search(r'\{[\s\S]*\}', content)
            parsed  = json.loads(m.group() if m else content)
            books   = [b for b in all_books if b.id in parsed.get('bookIds', [])]
            return {'books': [b.to_dict() for b in books],
                    'message': parsed.get('message', '')}, 200
        except Exception as e:
            return {'error': str(e)}, 500


# ─────────────────────────────────────────────
#  Admin resources
# ─────────────────────────────────────────────

class AdminUsersResource(Resource):
    @admin_required
    def get(self):
        return [u.to_dict() for u in User.query.order_by(User.created_at.desc()).all()], 200


def _save_cover(file):
    """Save uploaded cover image, return filename or ''."""
    if not file or not file.filename:
        return ''
    ext = file.filename.rsplit('.', 1)[-1].lower()
    if ext not in {'jpg', 'jpeg', 'png', 'webp'}:
        return ''
    ts       = int(datetime.utcnow().timestamp())
    filename = secure_filename(f"cover_{ts}.{ext}")
    folder   = os.path.join(current_app.root_path, 'static', 'covers')
    os.makedirs(folder, exist_ok=True)
    file.save(os.path.join(folder, filename))
    return filename


class AdminBooksResource(Resource):
    @admin_required
    def get(self):
        return [b.to_dict() for b in Book.query.order_by(Book.id).all()], 200

    @admin_required
    def post(self):
        # Accept multipart/form-data so the image file can be uploaded
        f = request.form

        title       = f.get('title', '').strip()
        author      = f.get('author', '').strip()
        price_str   = f.get('price', '0')
        category    = f.get('category', 'General').strip()
        description = f.get('description', '').strip()
        isbn        = f.get('isbn', '').strip()
        badge       = f.get('badge', '').strip()
        pages       = int(f.get('pages', 0) or 0)
        stock       = int(f.get('stock', 100) or 100)
        tags_raw    = f.get('tags', '')
        tags        = json.dumps([t.strip() for t in tags_raw.split(',') if t.strip()])

        if not title or not author:
            return {'error': 'Title and author are required'}, 400
        try:
            price = float(price_str)
        except ValueError:
            return {'error': 'Invalid price'}, 400

        cover_image = _save_cover(request.files.get('image'))

        book = Book(
            title=title, author=author, price=price,
            category=category, description=description,
            isbn=isbn, badge=badge, pages=pages,
            stock=stock, tags=tags,
            cover_image=cover_image,
        )
        db.session.add(book)
        db.session.commit()
        return book.to_dict(), 201


class AdminBookResource(Resource):
    @admin_required
    def patch(self, book_id):
        book = Book.query.get_or_404(book_id)
        data = request.get_json() or {}
        if 'stock' in data:
            book.stock = max(0, int(data['stock']))
        db.session.commit()
        return book.to_dict(), 200

    @admin_required
    def delete(self, book_id):
        book = Book.query.get_or_404(book_id)
        db.session.delete(book)
        db.session.commit()
        return {'message': 'Deleted'}, 200


class AdminOrdersResource(Resource):
    @admin_required
    def get(self):
        orders = Order.query.order_by(Order.created_at.desc()).all()
        return [o.to_dict() for o in orders], 200
