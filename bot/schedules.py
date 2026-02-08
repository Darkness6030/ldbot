import aiocron

from bot.database import recalculate_all_user_timeframes, update_available_coins
from bot.payments import update_exchange_rate


async def start_schedules():
    update_exchange_rate()
    update_available_coins()
    recalculate_all_user_timeframes()

    aiocron.crontab('0 * * * *', func=update_exchange_rate)
    aiocron.crontab('0 * * * *', func=update_available_coins)
    aiocron.crontab('0 * * * *', func=recalculate_all_user_timeframes)
