from .celery_workers import celery


@celery.task(bind=True, max_retries=3)
def send_order_confirmation(self, user_email, user_name, order_id, total):
    """Send an order-confirmation email via Flask-Mail."""
    try:
        from flask_mail import Message
        from . import mail

        msg = Message(
            subject=f'Order #{order_id} Confirmed — Folio 📚',
            recipients=[user_email],
            html=f'''
            <div style="font-family:sans-serif;max-width:520px;margin:auto;">
              <h2>Thanks for your order, {user_name}! 📚</h2>
              <p>Order <strong>#{order_id}</strong> — <strong>${total:.2f}</strong> — is confirmed.</p>
              <p>Your books will be delivered digitally. Happy reading!</p>
              <hr/>
              <small style="color:#888">Folio Book Store</small>
            </div>
            ''',
        )
        mail.send(msg)
    except Exception as exc:
        raise self.retry(exc=exc, countdown=60)


@celery.task
def send_welcome_email(user_email, user_name):
    """Send a welcome email to a new user."""
    try:
        from flask_mail import Message
        from . import mail

        msg = Message(
            subject='Welcome to Folio 📖',
            recipients=[user_email],
            html=f'''
            <div style="font-family:sans-serif;max-width:520px;margin:auto;">
              <h2>Welcome, {user_name}! 🎉</h2>
              <p>You're now part of Folio — your AI-powered book store.</p>
              <p>Browse millions of books, search by image, and get personalised picks.</p>
            </div>
            ''',
        )
        mail.send(msg)
    except Exception:
        pass  # welcome email failure is non-critical
