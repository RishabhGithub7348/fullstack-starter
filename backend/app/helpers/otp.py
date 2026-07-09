"""One-time-password generation for email verification."""

import random


def generate_otp(length: int = 6) -> str:
    """Generate a numeric OTP code as a zero-padded string."""
    return "".join(str(random.randint(0, 9)) for _ in range(length))
