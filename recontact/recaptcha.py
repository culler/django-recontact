import json
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import URLError

def verify_recaptcha(token, secret_key):
    """Return True if Google accepts the reCAPTCHA token."""
    if not token or not secret_key:
        return False
    data = urlencode({
        'secret': secret_key,
        'response': token,
    }).encode('ascii')
    request = Request(
        'https://www.google.com/recaptcha/api/siteverify',
        data=data
    )
    try:
        with urlopen(request, timeout=5) as response:
            result = json.loads(response.read().decode('utf-8'))
    except (URLError, OSError, ValueError):
        return False
    return (isinstance(result, dict) and result.get('success', False) is True)
