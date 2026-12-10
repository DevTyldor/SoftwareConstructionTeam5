import pytest
import requests


@pytest.fixture
def _data():
    return {
        'url': 'http://127.0.0.1:3000/api/v1/',
        'api_key': 'f4a5c6i7l8i9t0y1m2a3n4a5g6',
        'receiving_key': 'r2e4c6e8i0v3i5n7g9s',
        'shipping_key': 's1h3i5p7p9i2n4g6s8t',
    }


def make_supplier(supplier_id):
    return {
        'id': supplier_id,
        'code': 'SUP-' + str(supplier_id),
        'name': 'qwerty',
        'address': 'Wijnhaven 107',
        'city': 'Rotterdam',
        'zip_code': '3011 WN',
        'province': 'Zuid-Holland',
        'country': 'Netherlands',
        'contact_name': 'qwerty',
        'phone_number': '010-1234567',
        'reference': 'qwerty',
    }


# Happy flow

def test_get_suppliers(_data):
    url = _data['url'] + 'suppliers'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 200
    assert type(response.json()) == list


def test_get_supplier_by_id(_data):
    url = _data['url'] + 'suppliers/1'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 200
    assert response.json()['id'] == 1


def test_get_items_of_supplier(_data):
    url = _data['url'] + 'suppliers/1/items'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 200
    assert len(response.json()) > 0
    for item in response.json():
        assert item['supplier_id'] == 1


def test_post_supplier(_data):
    url = _data['url'] + 'suppliers'

    new_supplier = make_supplier(99901)

    try:
        response = requests.post(url, json=new_supplier, headers={'API_KEY': _data['api_key']})

        assert response.status_code == 201

        response = requests.get(url + '/99901', headers={'API_KEY': _data['api_key']})
        assert response.json() is not None
        assert response.json()['name'] == 'qwerty'
    finally:
        requests.delete(url + '/99901', headers={'API_KEY': _data['api_key']})


def test_put_supplier(_data):
    url = _data['url'] + 'suppliers/3'

    original = requests.get(url, headers={'API_KEY': _data['api_key']}).json()
    changed = dict(original)
    changed['name'] = 'qwerty'

    try:
        response = requests.put(url, json=changed, headers={'API_KEY': _data['api_key']})

        assert response.status_code == 200

        response = requests.get(url, headers={'API_KEY': _data['api_key']})
        assert response.json()['name'] == 'qwerty'
    finally:
        requests.put(url, json=original, headers={'API_KEY': _data['api_key']})


def test_delete_supplier(_data):
    url = _data['url'] + 'suppliers'

    requests.post(url, json=make_supplier(99902), headers={'API_KEY': _data['api_key']})

    response = requests.delete(url + '/99902', headers={'API_KEY': _data['api_key']})

    assert response.status_code == 200

    response = requests.get(url + '/99902', headers={'API_KEY': _data['api_key']})
    assert response.status_code == 404


# Bad flow

def test_get_supplier_negative_id(_data):
    url = _data['url'] + 'suppliers/-1'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 404


def test_get_supplier_that_does_not_exist(_data):
    url = _data['url'] + 'suppliers/999999'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 404


def test_get_items_of_supplier_that_does_not_exist(_data):
    url = _data['url'] + 'suppliers/999999/items'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 404


def test_get_supplier_wrong_path(_data):
    url = _data['url'] + 'suppliers/1/qwerty'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 404


def test_put_supplier_that_does_not_exist(_data):
    url = _data['url'] + 'suppliers/999999'

    response = requests.put(url, json=make_supplier(999999), headers={'API_KEY': _data['api_key']})

    assert response.status_code == 404


def test_delete_supplier_that_does_not_exist(_data):
    url = _data['url'] + 'suppliers/999999'

    response = requests.delete(url, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 404


# Validation flow

def test_post_supplier_only_id(_data):
    url = _data['url'] + 'suppliers'

    response = requests.post(url, json={'id': 99903}, headers={'API_KEY': _data['api_key']})
    status_code = response.status_code

    requests.delete(url + '/99903', headers={'API_KEY': _data['api_key']})

    assert status_code == 400


def test_post_supplier_existing_id(_data):
    url = _data['url'] + 'suppliers'

    requests.post(url, json=make_supplier(99904), headers={'API_KEY': _data['api_key']})

    response = requests.post(url, json=make_supplier(99904), headers={'API_KEY': _data['api_key']})
    status_code = response.status_code

    # Twice, in case both were saved
    requests.delete(url + '/99904', headers={'API_KEY': _data['api_key']})
    requests.delete(url + '/99904', headers={'API_KEY': _data['api_key']})

    assert status_code == 409


def test_put_supplier_different_id_in_body(_data):
    url = _data['url'] + 'suppliers'

    requests.post(url, json=make_supplier(99905), headers={'API_KEY': _data['api_key']})

    # Id 99906 in the body but id 99905 in the url
    response = requests.put(url + '/99905', json=make_supplier(99906), headers={'API_KEY': _data['api_key']})
    status_code = response.status_code

    requests.delete(url + '/99905', headers={'API_KEY': _data['api_key']})
    requests.delete(url + '/99906', headers={'API_KEY': _data['api_key']})

    assert status_code == 400


def test_put_supplier_only_name(_data):
    url = _data['url'] + 'suppliers'

    requests.post(url, json=make_supplier(99907), headers={'API_KEY': _data['api_key']})

    supplier = {'id': 99907, 'name': 'qwerty'}

    response = requests.put(url + '/99907', json=supplier, headers={'API_KEY': _data['api_key']})
    status_code = response.status_code

    requests.delete(url + '/99907', headers={'API_KEY': _data['api_key']})

    assert status_code == 400


# Error flow

def test_get_supplier_id_not_a_number(_data):
    url = _data['url'] + 'suppliers/abc'

    response = requests.get(url, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 400


def test_post_supplier_broken_json(_data):
    url = _data['url'] + 'suppliers'

    broken_json = '{"id": 99908, "name": '

    response = requests.post(url, data=broken_json, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 400


def test_put_supplier_broken_json(_data):
    url = _data['url'] + 'suppliers/1'

    broken_json = '{"id": 1, "name": '

    response = requests.put(url, data=broken_json, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 400


def test_put_supplier_id_not_a_number(_data):
    url = _data['url'] + 'suppliers/abc'

    response = requests.put(url, json=make_supplier(1), headers={'API_KEY': _data['api_key']})

    assert response.status_code == 400


def test_delete_supplier_id_not_a_number(_data):
    url = _data['url'] + 'suppliers/abc'

    response = requests.delete(url, headers={'API_KEY': _data['api_key']})

    assert response.status_code == 400


# Security flow

def test_get_suppliers_without_api_key(_data):
    url = _data['url'] + 'suppliers'

    response = requests.get(url)

    assert response.status_code == 401


def test_get_suppliers_with_wrong_api_key(_data):
    url = _data['url'] + 'suppliers'

    response = requests.get(url, headers={'API_KEY': 'qwerty'})

    assert response.status_code == 401


def test_post_supplier_without_api_key(_data):
    url = _data['url'] + 'suppliers'

    response = requests.post(url, json=make_supplier(99909))

    assert response.status_code == 401


def test_put_supplier_without_api_key(_data):
    url = _data['url'] + 'suppliers/1'

    response = requests.put(url, json=make_supplier(1))

    assert response.status_code == 401


def test_delete_supplier_without_api_key(_data):
    url = _data['url'] + 'suppliers/1'

    response = requests.delete(url)

    assert response.status_code == 401


def test_post_supplier_with_shipping_key(_data):
    url = _data['url'] + 'suppliers'

    response = requests.post(url, json=make_supplier(99910), headers={'API_KEY': _data['shipping_key']})
    status_code = response.status_code

    requests.delete(url + '/99910', headers={'API_KEY': _data['api_key']})

    assert status_code == 403


def test_delete_supplier_with_receiving_key(_data):
    url = _data['url'] + 'suppliers'

    requests.post(url, json=make_supplier(99911), headers={'API_KEY': _data['api_key']})

    response = requests.delete(url + '/99911', headers={'API_KEY': _data['receiving_key']})
    status_code = response.status_code

    requests.delete(url + '/99911', headers={'API_KEY': _data['api_key']})

    assert status_code == 403
