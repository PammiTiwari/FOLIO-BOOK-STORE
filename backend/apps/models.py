from . import db
from datetime import datetime
import json


class User(db.Model):
    __tablename__ = 'users'

    id            = db.Column(db.Integer, primary_key=True)
    name          = db.Column(db.String(100), nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role          = db.Column(db.String(20), default='user')
    avatar        = db.Column(db.String(10), default='📚')
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)

    cart_items = db.relationship('CartItem', backref='user', lazy=True, cascade='all, delete-orphan')
    orders     = db.relationship('Order',    backref='user', lazy=True)

    def to_dict(self):
        return {
            'id':         self.id,
            'name':       self.name,
            'email':      self.email,
            'role':       self.role,
            'avatar':     self.avatar,
            'created_at': self.created_at.isoformat(),
        }


class Book(db.Model):
    __tablename__ = 'books'

    id              = db.Column(db.Integer, primary_key=True)
    title           = db.Column(db.String(200), nullable=False)
    author          = db.Column(db.String(100), nullable=False)
    description     = db.Column(db.Text, default='')
    price           = db.Column(db.Float, nullable=False)
    category        = db.Column(db.String(50), default='General')
    cover_gradient  = db.Column(db.String(40), default='#333333,#555555')
    cover_image     = db.Column(db.String(200), default='')   # uploaded filename
    isbn            = db.Column(db.String(20), default='')
    rating          = db.Column(db.Float, default=4.0)
    reviews         = db.Column(db.Integer, default=0)
    tags            = db.Column(db.Text, default='[]')
    badge           = db.Column(db.String(50), default='')
    pages           = db.Column(db.Integer, default=0)
    stock           = db.Column(db.Integer, default=100)
    created_at      = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        if self.cover_image:
            cover_url = f'/static/covers/{self.cover_image}'
        elif self.isbn:
            cover_url = f'https://covers.openlibrary.org/b/isbn/{self.isbn}-L.jpg'
        else:
            cover_url = None
        return {
            'id':          self.id,
            'title':       self.title,
            'author':      self.author,
            'description': self.description,
            'price':       self.price,
            'category':    self.category,
            'gradient':    self.cover_gradient.split(','),
            'isbn':        self.isbn,
            'cover_url':   cover_url,
            'rating':      self.rating,
            'reviews':     self.reviews,
            'tags':        json.loads(self.tags or '[]'),
            'badge':       self.badge,
            'pages':       self.pages,
            'stock':       self.stock,
        }


class CartItem(db.Model):
    __tablename__ = 'cart_items'

    id       = db.Column(db.Integer, primary_key=True)
    user_id  = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    book_id  = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    added_at = db.Column(db.DateTime, default=datetime.utcnow)

    book = db.relationship('Book', lazy=True)

    def to_dict(self):
        return {
            'id':       self.id,
            'quantity': self.quantity,
            'book':     self.book.to_dict(),
            'added_at': self.added_at.isoformat(),
        }


class Order(db.Model):
    __tablename__ = 'orders'

    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    total      = db.Column(db.Float, nullable=False)
    status     = db.Column(db.String(20), default='confirmed')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    items = db.relationship('OrderItem', backref='order', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id':         self.id,
            'total':      self.total,
            'status':     self.status,
            'created_at': self.created_at.isoformat(),
            'items':      [i.to_dict() for i in self.items],
        }


class OrderItem(db.Model):
    __tablename__ = 'order_items'

    id                  = db.Column(db.Integer, primary_key=True)
    order_id            = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    book_id             = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    quantity            = db.Column(db.Integer, nullable=False)
    price_at_purchase   = db.Column(db.Float, nullable=False)

    book = db.relationship('Book', lazy=True)

    def to_dict(self):
        return {
            'id':                self.id,
            'quantity':          self.quantity,
            'price_at_purchase': self.price_at_purchase,
            'book':              self.book.to_dict(),
        }
