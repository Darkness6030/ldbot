from datetime import date, datetime

from sqlalchemy import create_engine, Column, BigInteger, String, Boolean, ForeignKey, ARRAY, Integer, Date, Sequence, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

from bot.config import *

Base = declarative_base()


class User(Base):
    __tablename__ = 'users'

    id = Column(BigInteger, primary_key=True)
    username = Column(String, nullable=False, unique=True)
    is_enabled = Column(Boolean, default=True)
    is_active = Column(Boolean, default=True)
    active_timeframes = Column(ARRAY(Integer), default=list)
    selected_coins = Column(ARRAY(String), default=list)
    selected_directions = Column(ARRAY(String), default=list)
    selected_volumes = Column(ARRAY(String), default=list)
    selected_amounts = Column(ARRAY(String), default=list)

    referrer_id = Column(BigInteger, ForeignKey('users.id'), nullable=True)
    referrer = relationship("User", remote_side=[id], backref="referrals")

    subscriptions = relationship("Subscription", back_populates="user")
    payouts = relationship("Payout", foreign_keys="[Payout.user_id]", back_populates="user")
    referral_payouts = relationship("Payout", foreign_keys="[Payout.referral_id]", back_populates="referral")

    @property
    def active_subscriptions(self):
        return [subscription for subscription in self.subscriptions if subscription.is_active]

    @property
    def confirmed_payouts(self):
        return [payout for payout in self.payouts if payout.is_confirmed and not payout.is_pending and not payout.is_paid]

    def recalculate_active_timeframes(self):
        timeframes = set()
        for subscription in self.active_subscriptions:
            timeframes.update(subscription.timeframes)

        self.active_timeframes = list(timeframes)


class Subscription(Base):
    __tablename__ = 'subscriptions'

    id = Column(Integer, Sequence('subscription_id_seq'), primary_key=True)
    user_id = Column(BigInteger, ForeignKey('users.id'))
    amount = Column(Integer, nullable=False)
    end_date = Column(Date, nullable=False)
    timeframes = Column(ARRAY(Integer), nullable=False)
    is_trial = Column(Boolean, default=False)

    user = relationship("User", back_populates="subscriptions")
    payout = relationship("Payout", back_populates="subscription", uselist=False)

    @property
    def is_active(self):
        return self.end_date >= date.today()


class Payout(Base):
    __tablename__ = 'payouts'

    id = Column(Integer, Sequence('payout_id_seq'), primary_key=True)
    user_id = Column(BigInteger, ForeignKey('users.id'))
    referral_id = Column(BigInteger, ForeignKey('users.id'))
    subscription_id = Column(Integer, ForeignKey('subscriptions.id'))
    is_paid = Column(Boolean, default=False)
    is_pending = Column(Boolean, default=False)

    user = relationship("User", foreign_keys=[user_id], back_populates="payouts")
    referral = relationship("User", foreign_keys=[referral_id], back_populates="referral_payouts")
    subscription = relationship("Subscription", back_populates="payout")

    @property
    def is_confirmed(self):
        return not self.subscription.is_active

    @property
    def amount(self):
        return self.subscription.amount * REFERRAL_PAYOUT_RATE


class Payment(Base):
    __tablename__ = 'payments'

    id = Column(Integer, Sequence('payment_id_seq'), primary_key=True)
    user_id = Column(BigInteger, ForeignKey('users.id'))
    amount = Column(Integer, nullable=False)
    email = Column(String, nullable=True)
    provider = Column(String, nullable=False)
    description = Column(String, nullable=False)
    subscription_duration = Column(Integer, nullable=False)
    subscription_timeframes = Column(ARRAY(Integer), nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)
    finished_at = Column(DateTime, nullable=True)

    external_payment_id = Column(BigInteger)
    payment_url = Column(String)


class Coin(Base):
    __tablename__ = 'coins'
    name = Column(String, primary_key=True)


engine = create_engine(POSTGRES_URL)
Base.metadata.create_all(engine)
