import requests


def bad(url, payload):
    # ruleid: requests-without-timeout
    requests.get(url, timeout=10)
    # ruleid: requests-without-timeout
    requests.post(url, json=payload, timeout=10)


def good(url, payload, options):
    # ok: requests-without-timeout
    requests.get(url, timeout=5)
    # ok: requests-without-timeout
    requests.post(url, json=payload, timeout=(3, 10))
    # ok: requests-without-timeout
    requests.get(url, **options)
    # ok: requests-without-timeout
    requests.Session()


def known_gap(url):
    session = requests.Session()
    # todoruleid: requests-without-timeout
    session.get(url)
