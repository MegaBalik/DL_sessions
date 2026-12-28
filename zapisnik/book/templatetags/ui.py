from decimal import Decimal

from django import template
from django.utils.formats import number_format
from django.utils.translation import gettext as _

register = template.Library()


@register.filter
def money(value):
    n = Decimal(value or 0)
    return (
        number_format(n, decimal_pos=0 if n == int(n) else 2, force_grouping=True) + " " + _("Kč")
    )


@register.filter
def clock(value):
    hours, minutes = divmod(int(value), 60)
    return (f"{hours} h " if hours else "") + (f"{minutes} min" if minutes or not hours else "")


@register.filter
def raw(value):
    return format(value, "f")


@register.simple_tag(takes_context=True)
def link(context, name, *args, **extra):
    from ..navigation import route

    return route(context["request"], name, *args, **extra)
