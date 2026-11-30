"""QR rendering, in one place (W3.2 / W3.3).

The patient token card (MP-25), the staff token slip (MP-12) and the public
tracking page all show the same QR. They must encode the same string, so the
encoder lives here instead of inside a route: a route can only choose *what* to
encode, never *how* -- and "what" is always :func:`common.tracking_tokens.tracking_url`,
which carries nothing but the opaque token.

The image is deliberately plain: black modules on white, quiet zone included, no
logo and no colour. A printed slip is read by whatever phone a patient owns, and
error correction level M tolerates a smudge without making the modules too small
to resolve at 80 mm.
"""

from io import BytesIO

from qrcode import QRCode
from qrcode.constants import ERROR_CORRECT_M

#: Error correction level. M recovers ~15% damage: enough for a receipt printed on
#: a thermal roll, without the extra modules level H would add.
QR_ERROR_CORRECTION = ERROR_CORRECT_M
QR_BOX_SIZE = 8
QR_BORDER = 2


def qr_png(payload: str, box_size: int = QR_BOX_SIZE,
           border: int = QR_BORDER) -> bytes:
    """PNG bytes for *payload*.

    ``fit=True`` lets the code grow to the smallest version that holds the data,
    so a longer public URL produces a slightly denser -- but still valid -- code
    rather than a truncated one.
    """
    if not payload:
        raise ValueError("a QR code needs a payload")
    qr = QRCode(version=1, error_correction=QR_ERROR_CORRECTION,
                box_size=box_size, border=border)
    qr.add_data(payload)
    qr.make(fit=True)
    image = qr.make_image(fill_color="black", back_color="white")
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def qr_modules(payload: str) -> list:
    """The module matrix for *payload* -- the encoder's own answer.

    Exposed so a test can prove that two payloads produce different codes, and
    that the code for a URL is the code for *that* URL, without needing a camera.
    """
    qr = QRCode(version=1, error_correction=QR_ERROR_CORRECTION,
                box_size=QR_BOX_SIZE, border=QR_BORDER)
    qr.add_data(payload)
    qr.make(fit=True)
    return qr.get_matrix()
