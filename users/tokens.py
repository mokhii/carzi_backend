from django.core.signing import TimestampSigner, BadSignature, SignatureExpired
from django.conf import settings


signer = TimestampSigner()


def make_activation_token(email):
    return signer.sign(email)


def verify_activation_token(token, max_age=60*60*24):
    try:
        email = signer.unsign(token, max_age=max_age)
        return email
    except (BadSignature, SignatureExpired):
        return None