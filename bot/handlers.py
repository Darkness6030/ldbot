import math
from datetime import date

from aiogram import Router, F, Bot, BaseMiddleware
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, ReactionTypeEmoji, ReplyKeyboardRemove, Update
from aiogram.utils.deep_linking import *
from dateutil.relativedelta import relativedelta

from bot import payments, database, config
from bot.config import *
from bot.keyboards import buy_subscription_keyboard, profile_keyboard, create_settings_keyboard, filters_keyboard, duration_keyboard, timeframes_keyboard, subscription_confirm_keyboard, payment_providers_keyboard, cancel_keyboard, referral_program_keyboard, payout_providers_keyboard, create_payment_keyboard, create_receipt_keyboard, create_select_coins_keyboard, coins_keyboard, directions_keyboard, amounts_keyboard, volumes_keyboard, select_directions_keyboard, \
    select_volumes_keyboard, select_amounts_keyboard, go_to_profile_keyboard
from bot.messages import *
from bot.models import User, Subscription, Payout, Payment
from bot.states import SubscriptionState, SelectionState, PayoutRequestState
from bot.utils import format_payouts, format_referrals, format_datetime, format_timeframes, format_profile_message, format_date, is_email, format_username, format_settings_message, format_filters_message, clamp, is_card_number, is_wallet_number, format_coins_message, format_volumes_message, format_amounts_message, format_directions_message

bot = Bot(BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
router = Router()


def reset_state(callback):
    callback.reset_state = True
    return callback


class ResetStateMiddleware(BaseMiddleware):
    async def __call__(self, callback, update: Update, data: dict):
        state = data.get('state')
        handler = data.get('handler')

        if state and handler and hasattr(handler.callback, 'reset_state'):
            await state.clear()

        return await callback(update, data)


class UserActiveMiddleware(BaseMiddleware):
    async def __call__(self, callback, update: Update, data: dict):
        event = update.message or update.callback_query
        if not event:
            return

        user = database.get_user(event.from_user.id)
        if user and not user.is_active:
            database.set_user_active(user)


router.message.middleware(ResetStateMiddleware())
router.message.middleware(UserActiveMiddleware())
router.callback_query.middleware(UserActiveMiddleware())


@router.message(Command("start"))
@reset_state
async def handle_start_command(message: Message, command: CommandObject):
    user = database.get_user(message.from_user.id)
    if user:
        await handle_profile_command(message)
        return

    username = message.from_user.username or message.from_user.full_name
    referrer = None

    if command.args:
        payload = decode_payload(command.args)
        if payload.isdigit():
            referrer = database.get_user(payload)

    database.add_user(User(id=message.from_user.id, username=username, referrer=referrer))
    await message.reply(WELCOME_MESSAGE, reply_markup=buy_subscription_keyboard)


@router.message(Command("profile"))
@reset_state
async def handle_profile_command(message: Message):
    user = database.get_user(message.from_user.id)
    if not user:
        return

    await message.reply(format_profile_message(user), reply_markup=profile_keyboard)


@router.message(Command("settings"))
@reset_state
async def handle_settings_command(message: Message):
    await handle_open_settings(message)


@router.message(Command("filters"))
@reset_state
async def handle_filters_command(message: Message):
    await handle_open_filters(message)


@router.message(Command('buy_subscription'))
@reset_state
async def handle_buy_subscription_command(message: Message, state: FSMContext):
    await handle_buy_subscription(message, state)


@router.message(Command('enable_notifications'))
@reset_state
async def handle_enable_notifications_command(message: Message):
    await handle_enable_notifications(message)


@router.message(Command('disable_notifications'))
@reset_state
async def handle_disable_notifications_command(message: Message):
    await handle_disable_notifications(message)


@router.message(Command("add_subscription"))
@reset_state
async def handle_add_subscription_command(message: Message, state: FSMContext, command: CommandObject):
    if message.from_user.id not in BOT_ADMINS:
        return

    if not command.args:
        await message.reply(NO_COMMAND_ARGS_MESSAGE.format(argument='ID или никнейм пользователя'))
        return

    user = database.get_user(command.args) if command.args.isdigit() else database.find_user_by_username(command.args)
    if not user:
        await message.reply(USER_NOT_FOUND_MESSAGE)
        return

    await state.update_data(user_id=user.id)
    await state.set_state(SubscriptionState.duration)
    await message.reply(DURATION_MESSAGE, reply_markup=duration_keyboard)


@router.message(Command("remove_subscriptions"))
@reset_state
async def handle_remove_subscriptions_command(message: Message, command: CommandObject):
    if message.from_user.id not in BOT_ADMINS:
        return

    if not command.args:
        await message.reply(NO_COMMAND_ARGS_MESSAGE.format(argument='ID или никнейм пользователя'))
        return

    user = database.get_user(command.args) if command.args.isdigit() else database.find_user_by_username(command.args)
    if not user:
        await message.reply(USER_NOT_FOUND_MESSAGE)
        return

    database.remove_subscriptions(user)
    await message.reply(SUBSCRIPTIONS_REMOVED_MESSAGE.format(
        user=format_username(user.username, True)
    ))


@router.message(Command('user_payouts'))
@reset_state
async def handle_user_payouts_command(message: Message, command: CommandObject):
    if message.from_user.id not in BOT_ADMINS:
        return

    if not command.args:
        await message.reply(NO_COMMAND_ARGS_MESSAGE.format(argument='ID или никнейм пользователя'))
        return

    user = database.get_user(command.args) if command.args.isdigit() else database.find_user_by_username(command.args)
    if not user:
        await message.reply(USER_NOT_FOUND_MESSAGE)
        return

    await message.reply(USER_PAYOUTS_MESSAGE.format(
        user=format_username(user.username, True),
        payouts_amount=len(user.payouts) if user.payouts else 0,
        payouts=format_payouts(user.payouts, True)
    ))


@router.message(Command('pay_payout'))
@reset_state
async def handle_pay_payout_command(message: Message, command: CommandObject):
    if message.from_user.id not in BOT_ADMINS:
        return

    if not command.args:
        await message.reply(NO_COMMAND_ARGS_MESSAGE.format(argument='ID выплаты'))
        return

    payout = database.get_payout(command.args) if command.args.isdigit() else None
    if not payout:
        await message.reply(USER_NOT_FOUND_MESSAGE)
        return

    if not payout.is_confirmed:
        await message.reply(PAYOUT_NOT_CONFIRMED_MESSAGE.format(date=format_date(payout.subscription.end_date)))
        return

    if payout.is_paid:
        await message.reply(PAYOUT_ALREADY_PAID_MESSAGE)
        return

    database.set_payout_paid(payout)
    await message.reply(PAYOUT_PAID_MESSAGE.format(
        id=payout.id,
        user=format_username(payout.user.username, True)
    ))


@router.message(F.text.in_({PROFILE_BUTTON, BACK_TO_PROFILE_BUTTON}))
@reset_state
async def handle_back_to_profile(message: Message):
    await handle_profile_command(message)


@router.message(F.text == BACK_TO_SETTINGS_BUTTON)
@reset_state
async def handle_back_to_settings(message: Message):
    await handle_open_settings(message)


@router.message(F.text == BACK_TO_FILTERS_BUTTON)
@reset_state
async def handle_back_to_filters(message: Message):
    await handle_filters_command(message)


@router.callback_query(F.data == GO_TO_PROFILE_BUTTON)
async def handle_profile_button(callback: CallbackQuery):
    user = database.get_user(callback.from_user.id)
    if not user:
        return

    await callback.message.reply(format_profile_message(user), reply_markup=profile_keyboard)


@router.callback_query(F.data == SUBSCRIPTION_BUTTON)
async def handle_subscription_button(callback: CallbackQuery, state: FSMContext):
    await state.set_state(SubscriptionState.duration)
    await callback.message.reply(DURATION_MESSAGE, reply_markup=duration_keyboard)


@router.callback_query(F.data == TRIAL_SUBSCRIPTION_BUTTON)
@reset_state
async def handle_trial_subscription_button(callback: CallbackQuery):
    user = database.get_user(callback.from_user.id)
    for subscription in user.subscriptions:
        if subscription.is_trial:
            await callback.message.reply(ALREADY_USED_TRIAL_MESSAGE)
            return

    subscription_end_date = date.today() + relativedelta(days=TRIAL_SUBSCRIPTION_DURATION)
    subscription = Subscription(
        user_id=callback.from_user.id,
        amount=0,
        end_date=subscription_end_date,
        timeframes=TRIAL_SUBSCRIPTION_TIMEFRAMES,
        is_trial=True
    )

    database.add_subscription(subscription)
    database.recalculate_user_timeframes(user)

    await callback.message.reply(
        TRIAL_SUBSCRIPTION_MESSAGE.format(date=format_date(subscription_end_date)),
        reply_markup=go_to_profile_keyboard
    )


@router.message(SubscriptionState.duration)
async def handle_duration_selection(message: Message, state: FSMContext):
    if message.text == CANCEL_BUTTON:
        await state.clear()
        await handle_profile_command(message)
        return

    if message.text not in SUBSCRIPTION_DURATIONS:
        return

    await state.update_data(duration=message.text)
    await state.set_state(SubscriptionState.timeframes)

    await message.reply(TIMEFRAMES_MESSAGE, reply_markup=timeframes_keyboard)


@router.message(SubscriptionState.timeframes)
async def handle_timeframes_selection(message: Message, state: FSMContext):
    if message.text == CANCEL_BUTTON:
        await state.clear()
        await handle_profile_command(message)
        return

    data = await state.get_data()
    data.setdefault('timeframes', [])

    if message.text == CONTINUE_BUTTON:
        duration = data['duration']
        timeframes = data['timeframes']

        if not timeframes:
            await message.reply(NO_TIMEFRAMES_MESSAGE)
            return

        subscription_discount = SUBSCRIPTION_DISCOUNTS[duration]
        subscription_cost = sum([SUBSCRIPTION_COSTS[timeframe] for timeframe in timeframes])

        final_subscription_cost = int(subscription_cost * subscription_discount)
        formatted_timeframes = '\n- '.join(sorted(timeframes, key=SUBSCRIPTION_TIMEFRAMES.get))

        user_id = data.get('user_id')
        if user_id:
            user = database.get_user(user_id)
            subscription = create_subscription(
                user=user,
                amount=0,
                subscription_duration=SUBSCRIPTION_DURATIONS[data['duration']],
                subscription_timeframes=[SUBSCRIPTION_TIMEFRAMES[timeframe] for timeframe in data['timeframes']]
            )

            await state.clear()
            await message.reply(SUBSCRIPTION_ADDED_MESSAGE.format(
                user=format_username(user.username, True),
                duration=duration,
                timeframes=formatted_timeframes,
                end_date=format_date(subscription.end_date)
            ))
            return

        await state.set_state(SubscriptionState.confirm)
        await message.reply(CONFIRM_MESSAGE.format(
            duration=duration,
            timeframes=formatted_timeframes,
            cost=final_subscription_cost
        ), reply_markup=subscription_confirm_keyboard)

    if message.text in SUBSCRIPTION_TIMEFRAMES:
        await state.update_data(timeframes=list({*data['timeframes'], message.text}))
        await message.react([ReactionTypeEmoji(emoji='👌')])


@router.message(SubscriptionState.confirm)
async def handle_confirmation(message: Message, state: FSMContext):
    if message.text == YES_PAY_BUTTON:
        await state.set_state(SubscriptionState.provider)
        await message.reply(SELECT_PAYMENT_PROVIDER_MESSAGE, reply_markup=payment_providers_keyboard)

    elif message.text == NO_RESET_BUTTON:
        await handle_profile_command(message)


@router.message(SubscriptionState.provider)
async def handle_payment_provider_selection(message: Message, state: FSMContext):
    if message.text == CANCEL_BUTTON:
        await state.clear()
        await handle_profile_command(message)
        return

    if message.text not in PAYMENT_PROVIDERS:
        return

    await state.update_data(provider=message.text)

    async def continue_tinkoff():
        await state.set_state(SubscriptionState.email)
        await message.reply(ENTER_EMAIL_MESSAGE, reply_markup=cancel_keyboard)

    async def continue_crypto_bot():
        await state.update_data(email=None)
        await create_payment(message, state)

    if message.text == 'Тинькофф':
        await continue_tinkoff()
    elif message.text == 'Crypto Bot':
        await continue_crypto_bot()


@router.message(SubscriptionState.email)
async def handle_email_input(message: Message, state: FSMContext):
    if message.text == CANCEL_BUTTON:
        await state.clear()
        await handle_profile_command(message)
        return

    if not is_email(message.text):
        await message.reply(NOT_AN_EMAIL_MESSAGE)
        return

    await state.update_data(email=message.text)
    await create_payment(message, state)


@router.message(SelectionState.coins)
async def handle_coins_selection(message: Message, state: FSMContext):
    if message.text == CANCEL_BUTTON:
        await state.clear()
        await handle_open_filters(message)
        return

    data = await state.get_data()
    data.setdefault('coins', [])

    if message.text == SAVE_BUTTON:
        coins = data['coins']
        if not coins:
            await message.reply(NO_COINS_MESSAGE)
            return

        user = database.get_user(message.from_user.id)
        database.set_user_selected_coins(user, coins)

        await state.clear()
        await handle_coins(message)

    if message.text == PREVIOUS_BUTTON:
        await open_coins_page(message, state, data['page'] - 1)
        return

    if message.text == NEXT_BUTTON:
        await open_coins_page(message, state, data['page'] + 1)
        return

    if message.text in config.AVAILABLE_COINS:
        await state.update_data(coins=list({*data['coins'], message.text}))
        await message.react([ReactionTypeEmoji(emoji='👌')])


@router.message(SelectionState.directions)
async def handle_directions_selection(message: Message, state: FSMContext):
    if message.text == CANCEL_BUTTON:
        await state.clear()
        await handle_open_filters(message)
        return

    data = await state.get_data()
    data.setdefault('directions', [])

    if message.text == SAVE_BUTTON:
        directions = data['directions']
        if not directions:
            await message.reply(NO_DIRECTIONS_MESSAGE)
            return

        user = database.get_user(message.from_user.id)
        database.set_user_selected_directions(user, directions)

        await state.clear()
        await handle_directions(message)

    if message.text in config.AVAILABLE_DIRECTIONS:
        await state.update_data(directions=list({*data['directions'], message.text}))
        await message.react([ReactionTypeEmoji(emoji='👌')])


@router.message(SelectionState.volumes)
async def handle_volumes_selection(message: Message, state: FSMContext):
    if message.text == CANCEL_BUTTON:
        await state.clear()
        await handle_open_filters(message)
        return

    data = await state.get_data()
    data.setdefault('volumes', [])

    if message.text == SAVE_BUTTON:
        volumes = data['volumes']
        if not volumes:
            await message.reply(NO_VOLUMES_MESSAGE)
            return

        user = database.get_user(message.from_user.id)
        database.set_user_selected_volumes(user, volumes)

        await state.clear()
        await handle_volumes(message)

    if message.text in config.AVAILABLE_VOLUMES:
        await state.update_data(volumes=list({*data['volumes'], message.text}))
        await message.react([ReactionTypeEmoji(emoji='👌')])


@router.message(SelectionState.amounts)
async def handle_amounts_selection(message: Message, state: FSMContext):
    if message.text == CANCEL_BUTTON:
        await state.clear()
        await handle_open_filters(message)
        return

    data = await state.get_data()
    data.setdefault('amounts', [])

    if message.text == SAVE_BUTTON:
        amounts = data['amounts']
        if not amounts:
            await message.reply(NO_AMOUNTS_MESSAGE)
            return

        user = database.get_user(message.from_user.id)
        database.set_user_selected_amounts(user, amounts)

        await state.clear()
        await handle_amounts(message)

    if message.text in config.AVAILABLE_AMOUNTS:
        await state.update_data(amounts=list({*data['amounts'], message.text}))
        await message.react([ReactionTypeEmoji(emoji='👌')])


@router.message(F.text == PARTNER_PROGRAM_BUTTON)
@reset_state
async def handle_partner_program(message: Message):
    user = database.get_user(message.from_user.id)
    if not user:
        return

    referral_link = await create_start_link(bot=bot, payload=user.id, encode=True)
    await message.reply(PARTNER_PROGRAM_MESSAGE.format(
        referral_link=referral_link,
        referrals_amount=len(user.referrals) if user.referrals else 0,
        payouts_amount=len(user.payouts) if user.payouts else 0,
        referral_percent=REFERRAL_PAYOUT_RATE * 100
    ), reply_markup=referral_program_keyboard)


@router.message(F.text == BUY_SUBSCRIPTION_BUTTON)
@reset_state
async def handle_buy_subscription(message: Message, state: FSMContext):
    user = database.get_user(message.from_user.id)
    if not user:
        return

    await state.set_state(SubscriptionState.duration)
    await message.reply(DURATION_MESSAGE, reply_markup=duration_keyboard)


@router.message(F.text == OPEN_SETTINGS_BUTTON)
@reset_state
async def handle_open_settings(message: Message):
    user = database.get_user(message.from_user.id)
    if not user:
        return

    await message.reply(format_settings_message(user), reply_markup=create_settings_keyboard(user))


@router.message(F.text == ENABLE_NOTIFICATIONS_BUTTON)
@reset_state
async def handle_enable_notifications(message: Message):
    user = database.get_user(message.from_user.id)
    if not user:
        return

    database.set_user_enabled(user, True)
    await handle_open_settings(message)


@router.message(F.text == DISABLE_NOTIFICATIONS_BUTTON)
@reset_state
async def handle_disable_notifications(message: Message):
    user = database.get_user(message.from_user.id)
    if not user:
        return

    database.set_user_enabled(user, False)
    await handle_open_settings(message)


@router.message(F.text == OPEN_FILTERS_BUTTON)
@reset_state
async def handle_open_filters(message: Message):
    user = database.get_user(message.from_user.id)
    if not user:
        return

    await message.reply(format_filters_message(user), reply_markup=filters_keyboard)


@router.message(F.text == COINS_BUTTON)
@reset_state
async def handle_coins(message: Message):
    user = database.get_user(message.from_user.id)
    if not user:
        return

    await message.reply(format_coins_message(user), reply_markup=coins_keyboard)


@router.message(F.text == DIRECTIONS_BUTTON)
@reset_state
async def handle_directions(message: Message):
    user = database.get_user(message.from_user.id)
    if not user:
        return

    await message.reply(format_directions_message(user), reply_markup=directions_keyboard)


@router.message(F.text == VOLUMES_BUTTON)
@reset_state
async def handle_volumes(message: Message):
    user = database.get_user(message.from_user.id)
    if not user:
        return

    await message.reply(format_volumes_message(user), reply_markup=volumes_keyboard)


@router.message(F.text == AMOUNTS_BUTTON)
@reset_state
async def handle_amounts(message: Message):
    user = database.get_user(message.from_user.id)
    if not user:
        return

    await message.reply(format_amounts_message(user), reply_markup=amounts_keyboard)


@router.message(F.text == RESET_FILTERS_BUTTON)
@reset_state
async def handle_reset_filters(message: Message):
    user = database.get_user(message.from_user.id)
    if not user:
        return

    database.reset_user_filters(user)
    await handle_open_filters(message)


@router.message(F.text == SELECT_COINS_BUTTON)
@reset_state
async def handle_select_coins(message: Message, state: FSMContext):
    user = database.get_user(message.from_user.id)
    if not user:
        return

    await state.set_state(SelectionState.coins)
    await open_coins_page(message, state, 1)


@router.message(F.text == RESET_COINS_BUTTON)
@reset_state
async def handle_reset_coins(message: Message):
    user = database.get_user(message.from_user.id)
    if not user:
        return

    database.set_user_selected_coins(user, list())
    await handle_coins(message)


@router.message(F.text == SELECT_DIRECTIONS_BUTTON)
@reset_state
async def handle_select_directions(message: Message, state: FSMContext):
    user = database.get_user(message.from_user.id)
    if not user:
        return

    await state.set_state(SelectionState.directions)
    await message.reply(SELECT_DIRECTIONS_MESSAGE, reply_markup=select_directions_keyboard)


@router.message(F.text == RESET_DIRECTIONS_BUTTON)
@reset_state
async def handle_reset_directions(message: Message):
    user = database.get_user(message.from_user.id)
    if not user:
        return

    database.set_user_selected_directions(user, list())
    await handle_directions(message)


@router.message(F.text == SELECT_VOLUMES_BUTTON)
@reset_state
async def handle_select_volumes(message: Message, state: FSMContext):
    user = database.get_user(message.from_user.id)
    if not user:
        return

    await state.set_state(SelectionState.volumes)
    await message.reply(SELECT_VOLUMES_MESSAGE, reply_markup=select_volumes_keyboard)


@router.message(F.text == RESET_VOLUMES_BUTTON)
@reset_state
async def handle_reset_volumes(message: Message):
    user = database.get_user(message.from_user.id)
    if not user:
        return

    database.set_user_selected_volumes(user, list())
    await handle_volumes(message)


@router.message(F.text == SELECT_AMOUNTS_BUTTON)
@reset_state
async def handle_select_amounts(message: Message, state: FSMContext):
    user = database.get_user(message.from_user.id)
    if not user:
        return

    await state.set_state(SelectionState.amounts)
    await message.reply(SELECT_AMOUNTS_MESSAGE, reply_markup=select_amounts_keyboard)


@router.message(F.text == RESET_AMOUNTS_BUTTON)
@reset_state
async def handle_reset_amounts(message: Message):
    user = database.get_user(message.from_user.id)
    if not user:
        return

    database.set_user_selected_amounts(user, list())
    await handle_amounts(message)


@router.message(F.text == OPEN_SUPPORT_BUTTON)
@reset_state
async def handle_open_support(message: Message):
    await message.reply(SUPPORT_CHAT_URL)


@router.callback_query(F.data.startswith('check'))
async def handle_check_payment(callback: CallbackQuery):
    payment_id = callback.data.split('-')[1]
    payment = database.get_payment(payment_id)

    if not payment:
        await callback.answer(PAYMENT_NOT_FOUND_ALERT, show_alert=True)
        return

    user = database.get_user(callback.from_user.id)
    temp = await callback.message.answer(WAIT_PAYMENT_MESSAGE, reply_markup=ReplyKeyboardRemove())

    try:
        status = payments.check_payment_status(payment)
        if status in ['CONFIRMED', 'PAID']:
            database.set_payment_finished(payment)
            await accept_payment(callback, user, payment)

        elif status == 'REJECTED':
            database.set_payment_finished(payment)
            await callback.message.edit_text(REJECTED_PAYMENT_MESSAGE, reply_markup=go_to_profile_keyboard)

        elif status == 'EXPIRED':
            database.set_payment_finished(payment)
            await callback.message.edit_text(EXPIRED_PAYMENT_MESSAGE, reply_markup=go_to_profile_keyboard)

        else:
            await callback.answer(NOT_DONE_PAYMENT_ALERT, show_alert=True)

    except:
        await callback.answer(API_ERROR_MESSAGE)
        raise

    finally:
        await temp.delete()


@router.callback_query(F.data.startswith('cancel'))
async def handle_cancel_payment(callback: CallbackQuery):
    payment_id = callback.data.split('-')[1]
    payment = database.get_payment(payment_id)

    if not payment:
        await callback.answer(PAYMENT_NOT_FOUND_ALERT, show_alert=True)
        return

    user = database.get_user(callback.from_user.id)
    temp = await callback.message.answer(WAIT_PAYMENT_MESSAGE, reply_markup=ReplyKeyboardRemove())

    try:
        status = payments.check_payment_status(payment)
        if status in ['CONFIRMED', 'PAID']:
            database.set_payment_finished(payment)
            await accept_payment(callback, user, payment)

        else:
            payments.cancel_payment(payment)
            await callback.message.edit_text(CANCELLED_PAYMENT_MESSAGE, reply_markup=go_to_profile_keyboard)

    except:
        await callback.message.edit_text(API_ERROR_MESSAGE)
        raise

    finally:
        await temp.delete()


@router.callback_query(F.data.startswith('receipt'))
async def handle_payment_receipt(callback: CallbackQuery):
    payment_id = callback.data.split('-')[1]
    payment = database.get_payment(payment_id)

    if not payment:
        await callback.answer(PAYMENT_NOT_FOUND_ALERT, show_alert=True)
        return

    await callback.message.reply(PAYMENT_RECEIPT_MESSAGE.format(
        id=payment.id,
        description=payment.description,
        timeframes=format_timeframes(payment.subscription_timeframes),
        amount=int(payment.amount),
        created_at=format_datetime(payment.created_at),
        finished_at=format_datetime(payment.finished_at),
        payment_id=payment.external_payment_id
    ))


@router.callback_query(F.data == VIEW_REFERRALS_BUTTON)
async def handle_view_referrals(callback: CallbackQuery):
    user = database.get_user(callback.from_user.id)
    if not user:
        return

    if not user.referrals:
        await callback.answer(NO_REFERRALS_MESSAGE, show_alert=True)
        return

    await callback.message.reply(REFERRALS_MESSAGE.format(
        referrals_amount=len(user.referrals),
        referrals=format_referrals(user.referrals)
    ))


@router.callback_query(F.data == VIEW_PAYOUTS_BUTTON)
async def handle_view_payouts(callback: CallbackQuery):
    user = database.get_user(callback.from_user.id)
    if not user:
        return

    if not user.payouts:
        await callback.answer(NO_PAYOUTS_MESSAGE, show_alert=True)
        return

    await callback.message.reply(PAYOUTS_MESSAGE.format(
        payouts_amount=len(user.payouts),
        payouts=format_payouts(user.payouts),
    ))


@router.callback_query(F.data == REQUEST_PAYOUTS_BUTTON)
async def handle_request_payouts(callback: CallbackQuery, state: FSMContext):
    user = database.get_user(callback.from_user.id)
    if not user:
        return

    if not user.confirmed_payouts:
        await callback.answer(NO_CONFIRMED_PAYOUTS_MESSAGE, show_alert=True)
        return

    await state.set_state(PayoutRequestState.provider)
    await callback.message.reply(SELECT_PAYOUT_PROVIDER_MESSAGE, reply_markup=payout_providers_keyboard)


@router.message(PayoutRequestState.provider)
async def handle_payout_provider_selection(message: Message, state: FSMContext):
    if message.text == CANCEL_BUTTON:
        await state.clear()
        await handle_partner_program(message)
        return

    if message.text not in PAYOUT_PROVIDERS:
        return

    await state.update_data(provider=message.text)

    async def continue_bank_card():
        await state.set_state(PayoutRequestState.card_number)
        await message.reply(ENTER_CARD_NUMBER_MESSAGE, reply_markup=cancel_keyboard)

    async def continue_crypto_bot():
        await state.set_state(PayoutRequestState.wallet_number)
        await message.reply(ENTER_WALLET_NUMBER_MESSAGE, reply_markup=cancel_keyboard)

    if message.text == 'Банковская карта':
        await continue_bank_card()
    elif message.text == 'Crypto Bot':
        await continue_crypto_bot()


@router.message(PayoutRequestState.card_number)
async def handle_card_number_input(message: Message, state: FSMContext):
    if message.text == CANCEL_BUTTON:
        await state.clear()
        await handle_partner_program(message)
        return

    if not is_card_number(message.text):
        return

    await state.update_data(card_number=message.text)
    await send_payout_request(message, state)


@router.message(PayoutRequestState.wallet_number)
async def handle_wallet_number_input(message: Message, state: FSMContext):
    if message.text == CANCEL_BUTTON:
        await state.clear()
        await handle_partner_program(message)
        return

    if not is_wallet_number(message.text):
        return

    await state.update_data(wallet_number=message.text)
    await send_payout_request(message, state)


async def create_payment(message: Message, state: FSMContext):
    temp = await message.answer(WAIT_PAYMENT_MESSAGE, reply_markup=ReplyKeyboardRemove())
    data = await state.get_data()

    subscription_discount = SUBSCRIPTION_DISCOUNTS[data['duration']]
    subscription_cost = sum(SUBSCRIPTION_COSTS[timeframe] for timeframe in data['timeframes'])
    final_subscription_cost = int(subscription_cost * subscription_discount)

    try:
        payment = payments.create_payment(Payment(
            user_id=message.from_user.id,
            amount=final_subscription_cost,
            email=data['email'],
            provider=data['provider'],
            description=PAYMENT_RECEIPT_DESCRIPTION.format(duration=data['duration']),
            subscription_duration=SUBSCRIPTION_DURATIONS[data['duration']],
            subscription_timeframes=[SUBSCRIPTION_TIMEFRAMES[timeframe] for timeframe in data['timeframes']]
        ))

        await state.clear()
        await state.set_state(SubscriptionState.payment)

        payment_messages = {
            'Тинькофф': TINKOFF_PAYMENT_MESSAGE,
            'Crypto Bot': CRYPTO_BOT_PAYMENT_MESSAGE
        }

        await message.reply(payment_messages[data['provider']].format(
            duration=data['duration'],
            provider=data['provider'],
            cost=final_subscription_cost,
            usdt_cost=final_subscription_cost / config.USDT_TO_RUB_RATE
        ), reply_markup=create_payment_keyboard(payment))

    except:
        await state.clear()
        await message.reply(API_ERROR_MESSAGE)
        raise

    finally:
        await temp.delete()


async def accept_payment(callback: CallbackQuery, user: User, payment: Payment):
    subscription = create_subscription(user, payment.amount, payment.subscription_duration, payment.subscription_timeframes)

    if user.referrer:
        database.add_payout(Payout(
            user_id=user.referrer_id,
            referral_id=user.id,
            subscription_id=subscription.id
        ))

    await callback.message.edit_text(
        CONFIRMED_PAYMENT_MESSAGE.format(date=format_date(subscription.end_date)),
        reply_markup=create_receipt_keyboard(payment)
    )


async def send_payout_request(message: Message, state: FSMContext):
    user = database.get_user(message.from_user.id)
    if not user or not user.confirmed_payouts:
        return

    data = await state.get_data()
    await state.clear()

    payouts_sum = sum(payout.amount for payout in user.confirmed_payouts)
    payout_messages = {
        'Банковская карта': CARD_PAYOUT_REQUEST_MESSAGE,
        'Crypto Bot': WALLET_PAYOUT_REQUEST_MESSAGE
    }

    await bot.send_message(
        BOT_PAYOUT_MANAGER,
        payout_messages[data['provider']].format(
            username=format_username(user.username, True),
            payouts=format_payouts(user.confirmed_payouts, True),
            payouts_sum=payouts_sum,
            card_number=data.get('card_number'),
            wallet_number=data.get('wallet_number')
        )
    )

    database.set_payouts_pending(user.confirmed_payouts)
    await message.reply(PAYOUT_REQUEST_SENT_MESSAGE.format(payouts_sum=payouts_sum))


async def open_coins_page(message: Message, state: FSMContext, page: int):
    pages = max(1, math.ceil(len(config.AVAILABLE_COINS) / COINS_PER_PAGE))
    page = clamp(page, 1, pages)

    start_index = (page - 1) * COINS_PER_PAGE
    end_index = start_index + COINS_PER_PAGE

    await state.update_data(page=page)
    await message.reply(SELECT_COINS_MESSAGE, reply_markup=create_select_coins_keyboard(config.AVAILABLE_COINS[start_index:end_index], page, pages))


def create_subscription(user, amount, subscription_duration, subscription_timeframes):
    subscription_end_date = date.today() + relativedelta(months=subscription_duration)
    subscription = Subscription(
        user_id=user.id,
        amount=amount,
        end_date=subscription_end_date,
        timeframes=subscription_timeframes
    )

    database.add_subscription(subscription)
    database.recalculate_user_timeframes(user)

    return subscription
