from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardButton, InlineKeyboardMarkup

from bot.config import *
from bot.messages import *
from bot.models import User, Payment
from bot.utils import reshape_array

subscription_button = InlineKeyboardButton(text=SUBSCRIPTION_BUTTON, callback_data=SUBSCRIPTION_BUTTON)
trial_subscription_button = InlineKeyboardButton(text=TRIAL_SUBSCRIPTION_BUTTON, callback_data=TRIAL_SUBSCRIPTION_BUTTON)
view_referrals_button = InlineKeyboardButton(text=VIEW_REFERRALS_BUTTON, callback_data=VIEW_REFERRALS_BUTTON)
view_payouts_button = InlineKeyboardButton(text=VIEW_PAYOUTS_BUTTON, callback_data=VIEW_PAYOUTS_BUTTON)
request_payouts_button = InlineKeyboardButton(text=REQUEST_PAYOUTS_BUTTON, callback_data=REQUEST_PAYOUTS_BUTTON)

continue_button = KeyboardButton(text=CONTINUE_BUTTON)
cancel_button = KeyboardButton(text=CANCEL_BUTTON)
save_button = KeyboardButton(text=SAVE_BUTTON)

profile_button = KeyboardButton(text=PROFILE_BUTTON)
back_to_profile_button = KeyboardButton(text=BACK_TO_PROFILE_BUTTON)
back_to_settings_button = KeyboardButton(text=BACK_TO_SETTINGS_BUTTON)
back_to_filters_button = KeyboardButton(text=BACK_TO_FILTERS_BUTTON)

go_to_profile_button = InlineKeyboardButton(text=GO_TO_PROFILE_BUTTON, callback_data=GO_TO_PROFILE_BUTTON)
go_to_profile_keyboard = InlineKeyboardMarkup(inline_keyboard=[[go_to_profile_button]])

previous_button = KeyboardButton(text=PREVIOUS_BUTTON)
next_button = KeyboardButton(text=NEXT_BUTTON)

pay_button = KeyboardButton(text=YES_PAY_BUTTON)
reset_button = KeyboardButton(text=NO_RESET_BUTTON)

partner_program_button = KeyboardButton(text=PARTNER_PROGRAM_BUTTON)
buy_subscription_button = KeyboardButton(text=BUY_SUBSCRIPTION_BUTTON)
open_settings_button = KeyboardButton(text=OPEN_SETTINGS_BUTTON)
open_support_button = KeyboardButton(text=OPEN_SUPPORT_BUTTON)

enable_notifications_button = KeyboardButton(text=ENABLE_NOTIFICATIONS_BUTTON)
disable_notifications_button = KeyboardButton(text=DISABLE_NOTIFICATIONS_BUTTON)
open_filters_button = KeyboardButton(text=OPEN_FILTERS_BUTTON)
reset_filters_button = KeyboardButton(text=RESET_FILTERS_BUTTON)

coins_button = KeyboardButton(text=COINS_BUTTON)
directions_button = KeyboardButton(text=DIRECTIONS_BUTTON)
volumes_button = KeyboardButton(text=VOLUMES_BUTTON)
amounts_button = KeyboardButton(text=AMOUNTS_BUTTON)

select_coins_button = KeyboardButton(text=SELECT_COINS_BUTTON)
select_directions_button = KeyboardButton(text=SELECT_DIRECTIONS_BUTTON)
select_volumes_button = KeyboardButton(text=SELECT_VOLUMES_BUTTON)
select_amounts_button = KeyboardButton(text=SELECT_AMOUNTS_BUTTON)

reset_coins_button = KeyboardButton(text=RESET_COINS_BUTTON)
reset_directions_button = KeyboardButton(text=RESET_DIRECTIONS_BUTTON)
reset_volumes_button = KeyboardButton(text=RESET_VOLUMES_BUTTON)
reset_amounts_button = KeyboardButton(text=RESET_AMOUNTS_BUTTON)

buy_subscription_keyboard = InlineKeyboardMarkup(inline_keyboard=[[subscription_button, trial_subscription_button]])
referral_program_keyboard = InlineKeyboardMarkup(inline_keyboard=[[view_referrals_button], [view_payouts_button], [request_payouts_button]])

cancel_keyboard = ReplyKeyboardMarkup(
    keyboard=[[cancel_button]],
    is_persistent=True,
    resize_keyboard=True
)

subscription_confirm_keyboard = ReplyKeyboardMarkup(
    keyboard=[[pay_button, reset_button]],
    is_persistent=True,
    resize_keyboard=True
)

duration_keyboard = ReplyKeyboardMarkup(
    keyboard=[
                 [KeyboardButton(text=text) for text in row] for row in
                 reshape_array(list(SUBSCRIPTION_DURATIONS.keys()), 2)
             ] + [[cancel_button]],
    is_persistent=True,
    resize_keyboard=True
)

timeframes_keyboard = ReplyKeyboardMarkup(
    keyboard=[
                 [KeyboardButton(text=text) for text in row] for row in
                 reshape_array(list(SUBSCRIPTION_TIMEFRAMES.keys()), 5)
             ] + [[continue_button, cancel_button]],
    is_persistent=True,
    resize_keyboard=True
)

payment_providers_keyboard = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text=text) for text in PAYMENT_PROVIDERS]] + [[cancel_button]],
    is_persistent=True,
    resize_keyboard=True
)

payout_providers_keyboard = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text=text) for text in PAYOUT_PROVIDERS]] + [[cancel_button]],
    is_persistent=True,
    resize_keyboard=True
)

profile_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [profile_button],
        [partner_program_button, buy_subscription_button],
        [open_settings_button, open_support_button]
    ],
    is_persistent=True,
    resize_keyboard=True
)

filters_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [coins_button, directions_button],
        [volumes_button, amounts_button],
        [reset_filters_button],
        [back_to_settings_button]
    ],
    is_persistent=True,
    resize_keyboard=True
)

coins_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [select_coins_button, reset_coins_button],
        [back_to_filters_button]
    ],
    is_persistent=True,
    resize_keyboard=True
)

directions_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [select_directions_button, reset_directions_button],
        [back_to_filters_button]
    ],
    is_persistent=True,
    resize_keyboard=True
)

volumes_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [select_volumes_button, reset_volumes_button],
        [back_to_filters_button]
    ],
    is_persistent=True,
    resize_keyboard=True
)

amounts_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [select_amounts_button, reset_amounts_button],
        [back_to_filters_button]
    ],
    is_persistent=True,
    resize_keyboard=True
)

select_directions_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text=text) for text in AVAILABLE_DIRECTIONS],
        [save_button, cancel_button]
    ],
    is_persistent=True,
    resize_keyboard=True
)

select_volumes_keyboard = ReplyKeyboardMarkup(
    keyboard=[
                 [KeyboardButton(text=text) for text in row] for row in
                 reshape_array(AVAILABLE_VOLUMES, 3)
             ] + [[save_button, cancel_button]],
    is_persistent=True,
    resize_keyboard=True
)

select_amounts_keyboard = ReplyKeyboardMarkup(
    keyboard=[
                 [KeyboardButton(text=text) for text in row] for row in
                 reshape_array(AVAILABLE_AMOUNTS, 3)
             ] + [[save_button, cancel_button]],
    is_persistent=True,
    resize_keyboard=True
)


def create_settings_keyboard(user: User) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [disable_notifications_button if user.is_enabled else enable_notifications_button, open_filters_button],
            [back_to_profile_button]
        ],
        is_persistent=True,
        resize_keyboard=True
    )


def create_select_coins_keyboard(coins, page, pages) -> ReplyKeyboardMarkup:
    keyboard = [
        [KeyboardButton(text=text) for text in row] for row in reshape_array(coins, 5)
    ]

    keyboard.append([previous_button, KeyboardButton(text=PAGE_BUTTON.format(page=page, pages=pages)), next_button])
    keyboard.append([save_button, cancel_button])

    return ReplyKeyboardMarkup(keyboard=keyboard, is_persistent=True, resize_keyboard=True)


def create_payment_keyboard(payment: Payment) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=PAYMENT_PAY_BUTTON, url=payment.payment_url)],
        [InlineKeyboardButton(text=PAYMENT_CHECK_BUTTON, callback_data=f'check-{payment.id}')],
        [InlineKeyboardButton(text=PAYMENT_CANCEL_BUTTON, callback_data=f'cancel-{payment.id}')]
    ])


def create_receipt_keyboard(payment: Payment) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=PAYMENT_RECEIPT_BUTTON, callback_data=f'receipt-{payment.id}'),
        go_to_profile_button
    ]])
