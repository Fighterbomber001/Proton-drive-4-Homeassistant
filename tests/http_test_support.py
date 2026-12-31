"""Real loopback HTTP sessions without optional asynchronous DNS discovery."""

from aiohttp import ClientSession, TCPConnector
from aiohttp.resolver import ThreadedResolver


def local_session():
    # All test servers use literal loopback addresses. The threaded resolver
    # also keeps these tests portable when HA installs aiodns on Windows.
    return ClientSession(connector=TCPConnector(resolver=ThreadedResolver()))
