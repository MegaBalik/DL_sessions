from decimal import Decimal, InvalidOperation
from django import template

register = template.Library()

@register.filter
def money(value):
    try:
        number = Decimal(value or 0)
        places = 0 if number == number.to_integral_value() else 2
        return f"{number:,.{places}f}".replace(",", "\u00a0").replace(".", ",") + " Kč"
    except (InvalidOperation, TypeError, ValueError):
        return "—"

@register.filter
def hours(value):
    return f"{(value or 0) / 60:.1f}".replace(".", ",")
