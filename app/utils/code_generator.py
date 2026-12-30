import secrets


def code_generator() -> str:
    return "".join(secrets.choice("0123456789") for _ in range(6))
