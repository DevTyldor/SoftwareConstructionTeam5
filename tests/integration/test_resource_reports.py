import csv
import io

import pytest
import requests


@pytest.fixture
def _data():
    return {
        'url': 'http://127.0.0.1:3000/api/v2/reports/',
        'api_key': 'gf38743yjf39kuf309fj8f30kvi908po39jv3uofjoi3',
        'analytics_key': 'd4s2a0b0a1n4a0l0y7t',
    }


# Happy flow

def test_get_orders_report(_data):
    url = _data['url'] + 'orders?format=csv'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 200
    assert response.headers['content-type'].startswith('text/csv')
    assert 'filename="orders.csv"' in response.headers['content-disposition']


def test_get_orders_report_columns(_data):
    url = _data['url'] + 'orders?format=csv'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    columns = response.text.splitlines()[0].split(';')
    assert columns == [
        'id',
        'client_id',
        'order_date',
        'request_date',
        'reference',
        'customer_po_number',
        'order_status',
        'shipping_notes',
        'warehouse_id',
        'ship_to_client_id',
        'bill_to_client_id',
        'created_at',
        'updated_at',
    ]


def test_get_orders_report_has_orders(_data):
    url = _data['url'] + 'orders?format=csv'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    reader = csv.DictReader(io.StringIO(response.text), delimiter=';')
    orders = list(reader)

    assert len(orders) > 0
    assert orders[0]['id'] != ''


def test_get_orders_report_with_analytics_key(_data):
    url = _data['url'] + 'orders?format=csv'

    response = requests.get(url, headers={'API_KEY': _data['analytics_key']})

    assert response.status_code == 200


def test_get_orders_report_status(_data):
    url = _data['url'] + 'orders?format=csv&status=Pending'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    reader = csv.DictReader(io.StringIO(response.text), delimiter=';')
    orders = list(reader)

    assert response.status_code == 200
    assert len(orders) > 0
    for order in orders:
        assert order['order_status'] == 'Pending'


def test_get_orders_report_from_and_to(_data):
    url = _data['url'] + 'orders?format=csv&from=2025-01-01&to=2025-03-31'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    reader = csv.DictReader(io.StringIO(response.text), delimiter=';')
    orders = list(reader)

    assert response.status_code == 200
    assert len(orders) > 0
    for order in orders:
        assert order['order_date'][:10] >= '2025-01-01'
        assert order['order_date'][:10] <= '2025-03-31'


def test_get_orders_report_from_and_to_same_day(_data):
    url = _data['url'] + 'orders?format=csv&from=2025-03-05&to=2025-03-05'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    reader = csv.DictReader(io.StringIO(response.text), delimiter=';')
    orders = list(reader)

    assert response.status_code == 200
    assert len(orders) > 0
    for order in orders:
        assert order['order_date'][:10] == '2025-03-05'


def test_get_orders_report_no_orders_found(_data):
    url = _data['url'] + 'orders?format=csv&from=2999-01-01'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 200
    assert len(response.text.splitlines()) == 1


# Bad flow

def test_get_orders_report_v1_path(_data):
    url = 'http://127.0.0.1:3000/api/v1/reports/orders?format=csv'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 404


def test_get_report_that_does_not_exist(_data):
    url = _data['url'] + 'qwerty?format=csv'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 404


def test_post_orders_report(_data):
    url = _data['url'] + 'orders?format=csv'

    response = requests.post(url, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 405


# Validation flow

def test_get_orders_report_without_format(_data):
    url = _data['url'] + 'orders'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 400


def test_get_orders_report_wrong_format(_data):
    url = _data['url'] + 'orders?format=json'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 400


def test_get_orders_report_from_after_to(_data):
    url = _data['url'] + 'orders?format=csv&from=2025-06-01&to=2025-01-01'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 400


def test_get_orders_report_status_lowercase(_data):
    url = _data['url'] + 'orders?format=csv&status=pending'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 400


def test_get_orders_report_status_that_does_not_exist(_data):
    url = _data['url'] + 'orders?format=csv&status=qwerty'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 400


def test_get_orders_report_empty_status(_data):
    url = _data['url'] + 'orders?format=csv&status='

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 400


# Error flow

def test_get_orders_report_from_not_a_date(_data):
    url = _data['url'] + 'orders?format=csv&from=qwerty'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 400


def test_get_orders_report_to_not_a_date(_data):
    url = _data['url'] + 'orders?format=csv&to=qwerty'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 400


def test_get_orders_report_month_13(_data):
    url = _data['url'] + 'orders?format=csv&from=2025-13-01'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 400


def test_get_orders_report_february_30(_data):
    url = _data['url'] + 'orders?format=csv&to=2025-02-30'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 400


def test_get_orders_report_dutch_date(_data):
    url = _data['url'] + 'orders?format=csv&from=01-01-2025'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 400


# Security flow

def test_get_orders_report_without_api_key(_data):
    url = _data['url'] + 'orders?format=csv'

    response = requests.get(url)

    assert response.status_code == 401


def test_get_orders_report_with_wrong_api_key(_data):
    url = _data['url'] + 'orders?format=csv'

    response = requests.get(url, headers={'API_KEY': 'verzonnenkey123'})

    assert response.status_code == 401
