import json
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from flask import Flask
from flask_restful import Api
from flask_cors import CORS

from apps import db, jwt, mail
from apps.config import Config
from apps.celery_workers import init_celery


def create_app():
    app = Flask(__name__, static_folder='static', template_folder='templates')
    app.config.from_object(Config)

    # Extensions
    db.init_app(app)
    jwt.init_app(app)
    mail.init_app(app)
    CORS(app, resources={r'/api/*': {'origins': '*'}})

    # Flask-RESTful
    api = Api(app)

    from apps.api import (
        AuthLoginResource, AuthRegisterResource, AuthMeResource,
        BooksResource, FeaturedBooksResource, BookResource,
        CartResource, CartItemResource,
        OrdersResource,
        AIImageSearchResource, AIRecommendResource,
        AdminUsersResource, AdminBooksResource, AdminBookResource,
        AdminOrdersResource,
    )

    api.add_resource(AuthLoginResource,    '/api/auth/login')
    api.add_resource(AuthRegisterResource, '/api/auth/register')
    api.add_resource(AuthMeResource,       '/api/auth/me')

    api.add_resource(BooksResource,        '/api/books')
    api.add_resource(FeaturedBooksResource,'/api/books/featured')
    api.add_resource(BookResource,         '/api/books/<int:book_id>')

    api.add_resource(CartResource,         '/api/cart')
    api.add_resource(CartItemResource,     '/api/cart/<int:item_id>')

    api.add_resource(OrdersResource,       '/api/orders')

    api.add_resource(AIImageSearchResource,'/api/ai/image-search')
    api.add_resource(AIRecommendResource,  '/api/ai/recommend')

    api.add_resource(AdminUsersResource,   '/api/admin/users')
    api.add_resource(AdminBooksResource,   '/api/admin/books')
    api.add_resource(AdminBookResource,    '/api/admin/books/<int:book_id>')
    api.add_resource(AdminOrdersResource,  '/api/admin/orders')

    # Celery
    init_celery(app)

    # Create tables + seed
    with app.app_context():
        db.create_all()
        _seed()

    return app


def _seed():
    from apps.models import User, Book
    from werkzeug.security import generate_password_hash

    if not User.query.first():
        db.session.add_all([
            User(name='Admin User', email='admin@folio.com',
                 password_hash=generate_password_hash('admin123'),
                 role='admin', avatar='👑'),
            User(name='Alex Chen', email='user@folio.com',
                 password_hash=generate_password_hash('user123'),
                 role='user', avatar='🦋'),
        ])
        db.session.commit()

    if not Book.query.first():
        from books_data import BOOKS
        for b in BOOKS:
            db.session.add(Book(
                title=b['title'], author=b['author'],
                description=b.get('description', ''),
                price=b['price'], category=b['category'],
                cover_gradient=','.join(b['gradient']),
                isbn=b.get('isbn', ''),
                rating=b['rating'], reviews=b['reviews'],
                tags=json.dumps(b.get('tags', [])),
                badge=b.get('badge', ''),
                pages=b.get('pages', 0),
                stock=100,
            ))
        db.session.commit()
        print(f'✅  Seeded {len(BOOKS)} books')


app = create_app()

if __name__ == '__main__':
    import os
    if not os.environ.get('WERKZEUG_RUN_MAIN'):
        os.system("fuser -k 5000/tcp 2>/dev/null")
    app.run(debug=True, port=5000)
