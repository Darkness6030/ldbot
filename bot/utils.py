import re

from bot.config import REVERSED_SUBSCRIPTION_TIMEFRAMES, AVAILABLE_COINS, AVAILABLE_DIRECTIONS, AVAILABLE_VOLUMES, AVAILABLE_AMOUNTS
from bot.database import User
from bot.messages import *


def format_profile_message(user: User) -> str:
    return PROFILE_MESSAGE.format(
        enabled="🔔" if user.is_enabled else "🔕",
        selected_coins=format_list(user.selected_coins, AVAILABLE_COINS) if user.selected_coins else ALL_INFO,
        selected_directions=format_list(user.selected_directions, AVAILABLE_DIRECTIONS) if user.selected_directions else ALL_INFO,
        selected_volumes=format_list(user.selected_volumes, AVAILABLE_VOLUMES) if user.selected_volumes else ALL_INFO,
        selected_amounts=format_list(user.selected_amounts, AVAILABLE_AMOUNTS) if user.selected_amounts else ALL_INFO,
        subscriptions=format_subscriptions(user.active_subscriptions) if user.active_subscriptions else NO_SUBSCRIPTIONS_INFO,
        timeframes=format_timeframes(user.active_timeframes) if user.active_timeframes else NO_TIMEFRAMES_INFO
    )


def format_settings_message(user: User) -> str:
    return SETTINGS_MESSAGE.format(
        enabled="🔔" if user.is_enabled else "🔕",
        selected_coins=format_list(user.selected_coins, AVAILABLE_COINS) if user.selected_coins else ALL_INFO,
        selected_directions=format_list(user.selected_directions, AVAILABLE_DIRECTIONS) if user.selected_directions else ALL_INFO,
        selected_volumes=format_list(user.selected_volumes, AVAILABLE_VOLUMES) if user.selected_volumes else ALL_INFO,
        selected_amounts=format_list(user.selected_amounts, AVAILABLE_AMOUNTS) if user.selected_amounts else ALL_INFO,
    )


def format_filters_message(user: User) -> str:
    return FILTERS_MESSAGE.format(
        selected_coins=format_list(user.selected_coins, AVAILABLE_COINS) if user.selected_coins else ALL_INFO,
        selected_directions=format_list(user.selected_directions, AVAILABLE_DIRECTIONS) if user.selected_directions else ALL_INFO,
        selected_volumes=format_list(user.selected_volumes, AVAILABLE_VOLUMES) if user.selected_volumes else ALL_INFO,
        selected_amounts=format_list(user.selected_amounts, AVAILABLE_AMOUNTS) if user.selected_amounts else ALL_INFO,
    )


def format_coins_message(user: User) -> str:
    return COINS_MESSAGE.format(selected_coins=format_list(user.selected_coins, AVAILABLE_COINS) if user.selected_coins else ALL_INFO)


def format_directions_message(user: User) -> str:
    return DIRECTIONS_MESSAGE.format(selected_directions=format_list(user.selected_directions, AVAILABLE_DIRECTIONS) if user.selected_directions else ALL_INFO)


def format_volumes_message(user: User) -> str:
    return VOLUMES_MESSAGE.format(selected_volumes=format_list(user.selected_volumes, AVAILABLE_VOLUMES) if user.selected_volumes else ALL_INFO)


def format_amounts_message(user: User) -> str:
    return AMOUNTS_MESSAGE.format(selected_amounts=format_list(user.selected_amounts, AVAILABLE_AMOUNTS) if user.selected_amounts else ALL_INFO)


def format_date(date) -> str:
    return date.strftime('%d.%m.%Y')


def format_datetime(datetime) -> str:
    return datetime.strftime('%d.%m.%Y %H:%M')


def format_list(values, available_values) -> str:
    return ', '.join([value for value in available_values if value in values])


def format_timeframes(timeframes) -> str:
    return ', '.join(REVERSED_SUBSCRIPTION_TIMEFRAMES[timeframe] for timeframe in sorted(timeframes))


def format_subscriptions(subscriptions) -> str:
    return '\n- '.join((TRIAL_SUBSCRIPTION_INFO if subscription.is_trial else SUBSCRIPTION_INFO).format(
        id=subscription.id,
        date=format_date(subscription.end_date),
        timeframes=format_timeframes(subscription.timeframes)
    ) for subscription in sorted(subscriptions, key=lambda subscription: subscription.is_trial))


def format_referrals(referrals, admin=False) -> str:
    return '\n- '.join(format_username(referral.username, admin) for referral in sorted(referrals, key=lambda referral: referral.username))


def format_payouts(payouts, admin=False) -> str:
    return '\n- '.join((ADMIN_PAYOUT_INFO if admin else USER_PAYOUT_INFO).format(
        id=payout.id,
        user=format_username(payout.referral.username, admin),
        date=format_date(payout.subscription.end_date),
        amount=int(payout.amount),
        status=get_payout_status(payout)
    ) for payout in sorted(payouts, key=lambda payout: (payout.is_paid, payout.is_pending, payout.is_confirmed, payout.id)))


def get_payout_status(payout) -> str:
    return PAYOUT_PAID if payout.is_paid else PAYOUT_PENDING if payout.is_pending else PAYOUT_CONFIRMED if payout.is_confirmed else PAYOUT_CREATED


def format_username(username: str, admin=False) -> str:
    return '@' + (username if admin else re.sub(r'(?<=.{2})([^ ])', '*', username))


def clamp(value, min_value, max_value):
    return max(min(value, max_value), min_value)


def reshape_array(array, width):
    return [array[i:i + width] for i in range(0, len(array), width)]


def is_email(text) -> bool:
    return re.match(r'^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$', text, re.I) is not None


def is_card_number(text) -> bool:
    return re.match(r'^(?:\d[ -]*?){13,19}$', text) is not None


def is_wallet_number(text) -> bool:
    return re.match(r'^[a-zA-Z0-9]{26,42}$', text) is not None
