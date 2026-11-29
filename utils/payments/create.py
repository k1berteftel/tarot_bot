import random
import uuid
import asyncio
import datetime
import logging
from aiohttp import ClientSession, ClientTimeout, TCPConnector

from aioplatega import Platega, PaymentDetails, PaymentMethodInt, PlategaAPIError, SubscriptionPaymentDetails, SubscriptionInterval
from aioplatega.enums.payment_status import PaymentStatus
from aioplatega.enums.subscription_status import SubscriptionStatus
from aioyookassa import YooKassa
from aioyookassa.types.payment import (Money, Confirmation, Receipt, Customer,
                                       PaymentItem, PaymentAmount, PaymentSubject, PaymentMode)
from aioyookassa.types.enum import PaymentStatus, ConfirmationType, Currency
from aioyookassa.types.params import CreatePaymentParams, GetPaymentsParams

from utils.decorators import retry_decorator
from config_data.config import Config, load_config

logger = logging.getLogger(__name__)
config: Config = load_config()
proxy = config.proxy

proxy = f'http://{proxy.login}:{proxy.password}@{proxy.ip}:{proxy.port}'


async def get_client() -> YooKassa:
    timeout = ClientTimeout(60)
    client = YooKassa(api_key=config.yookassa.secret_key, shop_id=config.yookassa.account_id, proxy=proxy,
                      timeout=timeout)  # proxy=proxy
    return client


async def get_yookassa_url(amount: float | int, description: str):
    timeout = ClientTimeout(60)
    client = YooKassa(api_key=config.yookassa.secret_key, shop_id=config.yookassa.account_id,
                      timeout=timeout)  # proxy=proxy

    params = CreatePaymentParams(
        amount=Money(value=float(amount), currency=Currency.RUB),
        confirmation=Confirmation(type=ConfirmationType.REDIRECT, return_url="https://t.me/VedmaAstroBot"),
        description=description,
        receipt=Receipt(
            customer=Customer(
                email='kkulis985@gmail.com'
            ),
            items=[
                PaymentItem(
                    description=description,
                    amount=PaymentAmount(value=float(amount), currency=Currency.RUB),
                    measure='another',
                    vat_code=1,
                    quantity=1,
                    payment_subject=PaymentSubject.PAYMENT,
                    payment_mode=PaymentMode.FULL_PAYMENT
                )
            ]
        )

    )
    payment = await client.payments.create_payment(params)

    await client.close()

    return {
        'url': payment.confirmation.url,
        'id': payment.id
    }


# print(asyncio.run(get_yookassa_url(100, 'Расклад таро')))


async def check_yookassa_payment(payment_id: str):
    client = await get_client()
    payment = await client.payments.get_payment(payment_id)
    await client.close()
    if payment.paid:
        return True
    return False


# result = (asyncio.run(get_yookassa_url(10.0, 'Тест')))
# print(result)
# asyncio.run(asyncio.sleep(5))
# print(asyncio.run(check_yookassa_payment(result.get('id'))))


client = Platega(
    merchant_id=config.platega.merchant_id,
    secret=config.platega.secret_key
)


@retry_decorator(3, 3)
async def get_platega_sbp(amount: float, user_id: int):
    try:
        data = await client.create_transaction(
            payment_method=PaymentMethodInt.SBP_QR,
            payment_details=PaymentDetails(
                amount=float(amount),
                currency='RUB'
            ),
            description=f'TgId:{user_id}',
            return_url='https://t.me/VedmaAstroBot',
            failed_url='https://t.me/VedmaAstroBot',
            payload=str(user_id),

        )
        # print(data.transaction_id, int(data.transaction_id), str(data.transaction_id))
        return {
            'url': data.redirect,
            'id': data.transaction_id
        }
    except PlategaAPIError as err:
        logger.error(err.message, err.errors, err.body)
        logger.error(err)
        return False
    except Exception as err:
        logger.error(err)
        return False
    finally:
        try:
            await client.close()
        except Exception:
            ...


@retry_decorator(3, 3)
async def get_platega_card(amount: float, user_id: int):
    try:
        data = await client.create_transaction(
            payment_method=PaymentMethodInt.CARDS_RUB,
            payment_details=PaymentDetails(
                amount=float(amount),
                currency='RUB'
            ),
            description=f'TgId:{user_id}',
            return_url='https://t.me/VedmaAstroBot',
            failed_url='https://t.me/VedmaAstroBot',
            payload=str(random.randint(100000, 999999)),

        )
        logger.info(data)
        # print(data.transaction_id, int(data.transaction_id), str(data.transaction_id))
        return {
            'url': data.redirect,
            'id': data.transaction_id
        }
    except PlategaAPIError as err:
        logger.error(str(err.errors))
        logger.error(f'platega api err: {err}')
        return False
    except Exception as err:
        print(err)
        return False
    finally:
        try:
            await client.close()
        except Exception:
            ...


async def create_platega_subscription(amount: int | float, user_id: int, trial: bool):
    url = f'https://app.platega.io/transaction/process'
    headers = {
        'X-MerchantId': config.platega.merchant_id,
        'X-Secret': config.platega.secret_key
    }
    if trial:
        interval = 1
        interval_count = 1
    else:
        interval = 3
        interval_count = 12
    data = {
        "paymentMethod": 6,
        "paymentDetails": {
            "amount": amount,
            "currency": "RUB",
            "interval": interval,
            "intervalCount": 1
        },
        "description": "Premium подписка",
        "metadata": {
            "user_email": f"{user_id}@telegram.org"
        }
    }
    async with ClientSession() as session:
        async with session.post(url, json=data, headers=headers) as response:
            print(await response.json())


async def activate_subscription(transaction_id, user_id: int):
    url = f'https://app.platega.io/subscription/{transaction_id}/start'
    headers = {
        'X-MerchantId': config.platega.merchant_id,
        'X-Secret': config.platega.secret_key
    }
    data = {
        'email': f'{user_id}@telegram.org'
    }
    async with ClientSession() as session:
        async with session.post(url, json=data, headers=headers) as response:
            print(await response.json())



# asyncio.run(activate_subscription('6736f366-ce7d-4838-9be1-1d39afc82641', 12511325))


# @retry_decorator(3, 3)
async def check_platega_transaction(transaction_id):
    print('here')
    client = Platega(
        merchant_id=config.platega.merchant_id,
        secret=config.platega.secret_key
    )
    transaction = await client.get_transaction_status(transaction_id)
    print('transaction')
    await client.close()
    return transaction.status == 'CONFIRMED'


# asyncio.run(create_platega_subscription(1, 8005178596, True))
# print(asyncio.run(check_platega_transaction(result.get('id'))))


async def testing():
    # url = f'https://app.platega.io//transaction/{transaction_id}'
    # headers = {
    #     'X-MerchantId': config.platega.merchant_id,
    #     'X-Secret': config.platega.secret_key
    # }
    subs = await client.list_subscriptions()
    for sub in subs.items:
        print(sub.__dict__)
        # await asyncio.sleep(0.75)
        # await client.cancel_subscription(sub.id)


# print(asyncio.run(testing()))

