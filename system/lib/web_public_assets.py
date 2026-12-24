# deps: []
# libs: []
# target: CP
"""Validate a trusted public route-to-bytes selection; never route to files."""
import re

MAX_ASSET_BYTES = 16 * 1024 * 1024
MAX_PUBLIC_BYTES = 64 * 1024 * 1024
MAX_ASSETS = 1024
_HTML = "text/html; charset=utf-8"
_JS = "text/javascript; charset=utf-8"
_CSS = "text/css; charset=utf-8"
_PATH = re.compile(r"/(?:[A-Za-z0-9_-][A-Za-z0-9_.-]*/)*[A-Za-z0-9_-][A-Za-z0-9_.-]*\Z")
_PAGE = re.compile(r"/(?:[A-Za-z0-9_-][A-Za-z0-9_.-]*/)*\Z")

def validate_public_assets(assets):
    """Copy the selected route table. Request paths never become file paths."""
    if type(assets) is not dict or len(assets) > MAX_ASSETS:
        raise ValueError("Invalid public asset table")
    result = {}
    total = 0
    for route, row in assets.items():
        if (type(route) is not str or len(route) > 512
                or not (_PATH.fullmatch(route) or _PAGE.fullmatch(route))
                or route == "/rest" or route.startswith("/rest/")
                or type(row) is not tuple or len(row) != 2
                or row[0] not in (_HTML, _JS, _CSS)
                or type(row[1]) is not bytes or len(row[1]) > MAX_ASSET_BYTES):
            raise ValueError("Invalid public asset")
        total += len(row[1])
        if total > MAX_PUBLIC_BYTES:
            raise ValueError("Public assets exceed limit")
        result[route] = row
    return result

