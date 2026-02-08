from datetime import datetime

from sqlalchemy.exc import OperationalError, SQLAlchemyError
from sqlalchemy.orm import sessionmaker

from bot import config
from bot.config import TOP_COINS
from bot.models import User, Payout, Payment, Subscription, Coin, engine

Session = sessionmaker(bind=engine)


class SessionManager:
    def __init__(self):
        self.session = Session()

    def refresh_session(self):
        self.session.close()
        self.session = Session()

    def handle_session_errors(self, func):
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except OperationalError:
                self.refresh_session()
                return func(*args, **kwargs)
            except SQLAlchemyError:
                self.session.rollback()
                raise

        return wrapper


manager = SessionManager()


@manager.handle_session_errors
def add_user(user: User):
    manager.session.add(user)
    manager.session.commit()


@manager.handle_session_errors
def get_user(user_id) -> User:
    return manager.session.get(User, user_id)  # type: ignore


@manager.handle_session_errors
def get_all_users() -> list:
    return manager.session.query(User).all()


@manager.handle_session_errors
def find_user_by_username(username: str) -> User:
    return manager.session.query(User).filter_by(username=username).first()  # type: ignore


@manager.handle_session_errors
def set_user_enabled(user: User, is_enabled: bool):
    user.is_enabled = is_enabled
    manager.session.commit()


@manager.handle_session_errors
def set_user_active(user: User, is_active: bool):
    user.is_active = is_active
    manager.session.commit()


@manager.handle_session_errors
def set_user_selected_coins(user: User, selected_coins: list):
    user.selected_coins = selected_coins
    manager.session.commit()


@manager.handle_session_errors
def set_user_selected_directions(user: User, selected_directions: list):
    user.selected_directions = selected_directions
    manager.session.commit()


@manager.handle_session_errors
def set_user_selected_volumes(user: User, selected_volumes: list):
    user.selected_volumes = selected_volumes
    manager.session.commit()


@manager.handle_session_errors
def set_user_selected_amounts(user: User, selected_amounts: list):
    user.selected_amounts = selected_amounts
    manager.session.commit()


@manager.handle_session_errors
def reset_user_filters(user: User):
    user.selected_coins = list()
    user.selected_directions = list()
    user.selected_volumes = list()
    user.selected_amounts = list()
    manager.session.commit()


@manager.handle_session_errors
def recalculate_user_timeframes(user: User):
    user.recalculate_active_timeframes()
    manager.session.commit()


@manager.handle_session_errors
def recalculate_all_user_timeframes():
    for user in get_all_users():
        user.recalculate_active_timeframes()
    manager.session.commit()


@manager.handle_session_errors
def add_subscription(subscription: Subscription):
    manager.session.add(subscription)
    manager.session.commit()


@manager.handle_session_errors
def remove_subscriptions(user: User):
    for subscription in user.subscriptions:
        manager.session.delete(subscription)
    manager.session.commit()


@manager.handle_session_errors
def get_subscription(subscription_id) -> Subscription:
    return manager.session.get(Subscription, subscription_id)  # type: ignore


@manager.handle_session_errors
def add_payout(payout: Payout):
    manager.session.add(payout)
    manager.session.commit()


@manager.handle_session_errors
def get_payout(payout_id) -> Payout:
    return manager.session.get(Payout, payout_id)  # type: ignore


@manager.handle_session_errors
def set_payout_paid(payout: Payout):
    payout.is_paid = True
    manager.session.commit()


@manager.handle_session_errors
def set_payouts_pending(payouts: list):
    for payout in payouts:
        payout.is_pending = True
    manager.session.commit()


@manager.handle_session_errors
def add_payment(payment: Payment):
    manager.session.add(payment)
    manager.session.commit()


@manager.handle_session_errors
def get_payment(payment_id) -> Payment:
    return manager.session.get(Payment, payment_id)  # type: ignore


@manager.handle_session_errors
def set_payment_id(payment: Payment, external_payment_id: int):
    payment.external_payment_id = external_payment_id
    manager.session.commit()


@manager.handle_session_errors
def set_payment_url(payment: Payment, payment_url: str):
    payment.payment_url = payment_url
    manager.session.commit()


@manager.handle_session_errors
def set_payment_created(payment: Payment):
    payment.created_at = datetime.utcnow()
    manager.session.commit()


@manager.handle_session_errors
def set_payment_finished(payment: Payment):
    payment.finished_at = datetime.utcnow()
    manager.session.commit()


@manager.handle_session_errors
def get_coin(name: str) -> Coin:
    return manager.session.get(Coin, name)  # type: ignore


@manager.handle_session_errors
def get_all_coins() -> list:
    return manager.session.query(Coin).all()


@manager.handle_session_errors
def update_available_coins():
    all_coins = {coin.name for coin in get_all_coins()}
    top_coins = [coin for coin in TOP_COINS if coin in all_coins]
    config.AVAILABLE_COINS = top_coins + list(sorted(all_coins - set(top_coins)))
