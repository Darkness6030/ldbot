import hashlib

import requests
from requests.exceptions import HTTPError

from bot import database, config
from bot.config import BINANCE_SYMBOL, TINKOFF_TERMINAL_KEY, TINKOFF_BASE_URL, BOT_URL, CRYPTO_PAY_API_TOKEN, CRYPTO_PAY_BASE_URL, TINKOFF_TERMINAL_PASSWORD, BINANCE_API_URL

from bot.models import Payment


def update_exchange_rate():
    params = {
        'symbol': BINANCE_SYMBOL
    }

    try:
        response = requests.get(BINANCE_API_URL, params=params)
        response.raise_for_status()
    except HTTPError:
        return

    config.USDT_TO_RUB_RATE = float(response.json()["price"])


def create_payment(payment: Payment) -> Payment:
    database.add_payment(payment)

    payment_creation_functions = {
        'Тинькофф': create_tinkoff_payment,
        'Crypto Bot': create_crypto_bot_payment
    }

    payment_id, payment_url = payment_creation_functions[payment.provider](payment)
    database.set_payment_created(payment)
    database.set_payment_id(payment, payment_id)
    database.set_payment_url(payment, payment_url)

    return payment


def cancel_payment(payment: Payment) -> None:
    database.set_payment_finished(payment)

    payment_cancellation_functions = {
        'Тинькофф': cancel_tinkoff_payment,
        'Crypto Bot': cancel_crypto_bot_payment
    }

    payment_cancellation_functions[payment.provider](payment)


def check_payment_status(payment: Payment) -> str:
    payment_status_functions = {
        'Тинькофф': check_tinkoff_payment_status,
        'Crypto Bot': check_crypto_bot_payment_status
    }

    return payment_status_functions[payment.provider](payment)


def create_tinkoff_payment(payment: Payment):
    data = {
        'TerminalKey': TINKOFF_TERMINAL_KEY,
        'Amount': payment.amount * 100,
        'OrderId': payment.id,
        'Description': payment.description
    }

    token = generate_tinkoff_token(data)
    data['Token'] = token

    receipt = generate_tinkoff_receipt(data, payment.email)
    data['Receipt'] = receipt

    response = requests.post(f"{TINKOFF_BASE_URL}Init", json=data)
    response.raise_for_status()

    response_data = response.json()
    return response_data['PaymentId'], response_data['PaymentURL']


def cancel_tinkoff_payment(payment: Payment):
    data = {
        'TerminalKey': TINKOFF_TERMINAL_KEY,
        'PaymentId': payment.external_payment_id
    }

    token = generate_tinkoff_token(data)
    data['Token'] = token

    response = requests.post(f"{TINKOFF_BASE_URL}Cancel", json=data)
    response.raise_for_status()


def check_tinkoff_payment_status(payment: Payment) -> str:
    data = {
        'TerminalKey': TINKOFF_TERMINAL_KEY,
        'PaymentId': payment.external_payment_id
    }

    token = generate_tinkoff_token(data)
    data['Token'] = token

    response = requests.post(f"{TINKOFF_BASE_URL}GetState", json=data)
    response.raise_for_status()

    response_data = response.json()
    return response_data['Status']


def create_crypto_bot_payment(payment: Payment):
    data = {
        'asset': 'USDT',
        'amount': payment.amount / config.USDT_TO_RUB_RATE,
        'description': payment.description,
        'paid_btn_name': 'callback',
        'paid_btn_url': BOT_URL
    }

    headers = {
        'Crypto-Pay-API-Token': CRYPTO_PAY_API_TOKEN
    }

    response = requests.post(f"{CRYPTO_PAY_BASE_URL}createInvoice", json=data, headers=headers)
    response.raise_for_status()

    response_data = response.json()['result']
    return response_data['invoice_id'], response_data['pay_url']


def cancel_crypto_bot_payment(payment: Payment):
    data = {
        'invoice_id': payment.external_payment_id
    }

    headers = {
        'Crypto-Pay-API-Token': CRYPTO_PAY_API_TOKEN
    }

    response = requests.post(f"{CRYPTO_PAY_BASE_URL}deleteInvoice", json=data, headers=headers)
    response.raise_for_status()


def check_crypto_bot_payment_status(payment: Payment) -> str:
    data = {
        'invoice_ids': [payment.external_payment_id]
    }

    headers = {
        'Crypto-Pay-API-Token': CRYPTO_PAY_API_TOKEN
    }

    response = requests.post(f"{CRYPTO_PAY_BASE_URL}getInvoices", json=data, headers=headers)
    response.raise_for_status()

    response_data = response.json()['result']
    return response_data['items'][0]['status'].upper()


def generate_tinkoff_token(data: dict) -> str:
    data['Password'] = TINKOFF_TERMINAL_PASSWORD
    token = ''.join(str(value) for _, value in sorted(data.items()))

    return hashlib.sha256(token.encode('utf-8')).hexdigest()


def generate_tinkoff_receipt(data: dict, email: str) -> dict:
    return {
        'Email': email,
        'Taxation': 'osn',
        'Items': [
            {
                'Name': 'Предоставление услуги',
                'Price': data['Amount'],
                'Amount': data['Amount'],
                'Quantity': 1,
                'Tax': 'none',
            }
        ]
    }
