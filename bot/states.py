from aiogram.fsm.state import StatesGroup, State


class SubscriptionState(StatesGroup):
    duration = State()
    timeframes = State()
    confirm = State()
    provider = State()
    email = State()
    payment = State()


class SelectionState(StatesGroup):
    coins = State()
    directions = State()
    volumes = State()
    amounts = State()


class PayoutRequestState(StatesGroup):
    provider = State()
    card_number = State()
    wallet_number = State()
