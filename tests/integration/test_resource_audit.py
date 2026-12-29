import pytest
import requests


@pytest.fixture
def _data():
    return {
        'url': 'http://127.0.0.1:3000/api/v2/audit/inventory',
        'v1_url': 'http://127.0.0.1:3000/api/v1/',
        'api_key': 'gf38743yjf39kuf309fj8f30kvi908po39jv3uofjoi3',
        'receiving_key': 'r2e4c6e8i0v3i5n7g9s',
        'analytics_key': 'd4s2a0b0a1n4a0l0y7t',
    }


def get_free_location(_data):
    inventories = requests.get(_data['v1_url'] + 'inventories', headers={'API_KEY': _data['api_key']}).json()
    used = [row['location_id'] for row in inventories if row['item_id'] == 2]

    location_id = 2
    while location_id in used:
        location_id = location_id + 1
    return location_id


def post_inventory(_data, location_id, quantity):
    inventory = {'item_id': 2, 'location_id': location_id, 'quantity_on_hand': quantity}
    response = requests.post(_data['v1_url'] + 'inventories', json=inventory, headers={'API_KEY': _data['receiving_key']})
    assert response.status_code == 201


def commit_transfer(_data, from_location_id, to_location_id, amount):
    headers = {'API_KEY': _data['api_key']}
    requests.delete(_data['v1_url'] + 'transfers/99980', headers=headers)

    transfer = {
        'id': 99980,
        'reference': 'TRF-099980',
        'from_location_id': from_location_id,
        'to_location_id': to_location_id,
        'items': [{'item_id': 2, 'amount': amount}],
    }
    response = requests.post(_data['v1_url'] + 'transfers', json=transfer, headers=headers)
    assert response.status_code == 201

    response = requests.put(_data['v1_url'] + 'transfers/99980/commit', headers={'API_KEY': _data['receiving_key']})
    requests.delete(_data['v1_url'] + 'transfers/99980', headers=headers)
    return response


def get_audit_rows(_data, location_id):
    response = requests.get(_data['url'] + '?item=2', headers={'API_KEY': _data['api_key']})
    assert response.status_code == 200
    return [row for row in response.json() if row['location_id'] == location_id]


# Happy flow

def test_get_audit(_data):
    response = requests.get(_data['url'], headers={'API_KEY': _data['api_key']})

    assert response.status_code == 200
    assert type(response.json()) == list


def test_get_audit_with_analytics_key(_data):
    response = requests.get(_data['url'], headers={'API_KEY': _data['analytics_key']})

    assert response.status_code == 200


def test_audit_new_inventory(_data):
    location_id = get_free_location(_data)
    post_inventory(_data, location_id, 10)

    rows = get_audit_rows(_data, location_id)

    assert [row['field'] for row in rows] == [
        'quantity_on_hand',
        'quantity_expected',
        'quantity_ordered',
        'quantity_allocated',
    ]
    assert [row['new_value'] for row in rows] == [10, 0, 0, 0]
    for row in rows:
        assert row['old_value'] is None
        assert row['action'] == 'inventory created'
        assert row['app'] == 'receiving_station'
        assert row['changed_at'] != ''


def test_audit_changed_inventory(_data):
    location_id = get_free_location(_data)
    post_inventory(_data, location_id, 10)
    before = get_audit_rows(_data, location_id)

    post_inventory(_data, location_id, 25)
    rows = get_audit_rows(_data, location_id)[len(before):]

    assert len(rows) == 1
    assert rows[0]['action'] == 'inventory updated'
    assert rows[0]['field'] == 'quantity_on_hand'
    assert rows[0]['old_value'] == 10
    assert rows[0]['new_value'] == 25


def test_audit_same_inventory(_data):
    location_id = get_free_location(_data)
    post_inventory(_data, location_id, 10)
    before = get_audit_rows(_data, location_id)

    post_inventory(_data, location_id, 10)

    assert get_audit_rows(_data, location_id) == before


def test_audit_commit_transfer(_data):
    from_location_id = get_free_location(_data)
    post_inventory(_data, from_location_id, 100)
    to_location_id = get_free_location(_data)
    post_inventory(_data, to_location_id, 5)

    response = commit_transfer(_data, from_location_id, to_location_id, 30)
    assert response.status_code == 200

    row = get_audit_rows(_data, from_location_id)[-1]
    assert row['action'] == 'transfer committed'
    assert row['app'] == 'receiving_station'
    assert row['old_value'] == 100
    assert row['new_value'] == 70

    row = get_audit_rows(_data, to_location_id)[-1]
    assert row['action'] == 'transfer committed'
    assert row['app'] == 'receiving_station'
    assert row['old_value'] == 5
    assert row['new_value'] == 35


def test_audit_commit_transfer_to_new_location(_data):
    from_location_id = get_free_location(_data)
    post_inventory(_data, from_location_id, 100)
    to_location_id = get_free_location(_data)

    response = commit_transfer(_data, from_location_id, to_location_id, 30)
    assert response.status_code == 200

    rows = get_audit_rows(_data, to_location_id)
    assert len(rows) == 4
    assert rows[0]['action'] == 'transfer committed'
    assert rows[0]['old_value'] is None
    assert rows[0]['new_value'] == 30


def test_get_audit_item(_data):
    location_id = get_free_location(_data)
    post_inventory(_data, location_id, 10)

    response = requests.get(_data['url'] + '?item=2', headers={'API_KEY': _data['api_key']})

    assert response.status_code == 200
    assert len(response.json()) > 0
    for row in response.json():
        assert row['item_id'] == 2


def test_get_audit_from_and_to_same_day(_data):
    location_id = get_free_location(_data)
    post_inventory(_data, location_id, 10)
    new_row = get_audit_rows(_data, location_id)[0]
    day = new_row['changed_at'][:10]

    response = requests.get(_data['url'] + '?from=' + day + '&to=' + day, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 200
    assert new_row in response.json()
    for row in response.json():
        assert row['changed_at'][:10] == day


def test_get_audit_nothing_found(_data):
    for query in ['?item=999999', '?from=2999-01-01', '?to=2000-01-01']:
        response = requests.get(_data['url'] + query, headers={'API_KEY': _data['api_key']})

        assert response.status_code == 200
        assert response.json() == []


# Bad flow

def test_audit_failed_commit(_data):
    from_location_id = get_free_location(_data)
    post_inventory(_data, from_location_id, 10)
    to_location_id = get_free_location(_data)
    before = get_audit_rows(_data, from_location_id)

    response = commit_transfer(_data, from_location_id, to_location_id, 999999)

    assert response.status_code == 400
    assert get_audit_rows(_data, from_location_id) == before
    assert get_audit_rows(_data, to_location_id) == []


def test_get_audit_v1_path(_data):
    response = requests.get(_data['v1_url'] + 'audit/inventory', headers={'API_KEY': _data['api_key']})

    assert response.status_code == 404


def test_audit_cant_be_changed(_data):
    headers = {'API_KEY': _data['api_key']}

    assert requests.post(_data['url'], json={}, headers=headers).status_code == 405
    assert requests.put(_data['url'], json={}, headers=headers).status_code == 405
    assert requests.delete(_data['url'], headers=headers).status_code == 405


# Validation flow

def test_get_audit_item_zero(_data):
    response = requests.get(_data['url'] + '?item=0', headers={'API_KEY': _data['api_key']})

    assert response.status_code == 400


def test_get_audit_negative_item(_data):
    response = requests.get(_data['url'] + '?item=-1', headers={'API_KEY': _data['api_key']})

    assert response.status_code == 400


def test_get_audit_empty_item(_data):
    response = requests.get(_data['url'] + '?item=', headers={'API_KEY': _data['api_key']})

    assert response.status_code == 400


def test_get_audit_from_after_to(_data):
    response = requests.get(_data['url'] + '?from=2026-12-31&to=2026-12-01', headers={'API_KEY': _data['api_key']})

    assert response.status_code == 400


# Error flow

def test_get_audit_item_not_a_number(_data):
    response = requests.get(_data['url'] + '?item=abc', headers={'API_KEY': _data['api_key']})

    assert response.status_code == 400


def test_get_audit_from_not_a_date(_data):
    response = requests.get(_data['url'] + '?from=qwerty', headers={'API_KEY': _data['api_key']})

    assert response.status_code == 400


def test_get_audit_to_february_30(_data):
    response = requests.get(_data['url'] + '?to=2026-02-30', headers={'API_KEY': _data['api_key']})

    assert response.status_code == 400


# Security flow

def test_get_audit_without_api_key(_data):
    response = requests.get(_data['url'])

    assert response.status_code == 401


def test_get_audit_with_wrong_api_key(_data):
    response = requests.get(_data['url'], headers={'API_KEY': 'verzonnenkey123'})

    assert response.status_code == 401
