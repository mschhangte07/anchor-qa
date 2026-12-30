import os
from enum import StrEnum

from jinja2 import Environment, FileSystemLoader

BASE_DIR: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE_DIR = os.path.join(BASE_DIR, 'templates')

template_env = Environment(loader=FileSystemLoader(TEMPLATE_DIR))

class EmailTemplate(StrEnum):
    EMAIL_VERIFICATION = "email_verification.html",
    PASSWORD_RESET = "password_reset.html",

def render_email_template(template_name: EmailTemplate | str, **context: object) -> str:
    template = template_env.get_template(f"email/{template_name}")
    return template.render(**context)
