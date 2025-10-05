from django import template

register = template.Library()

@register.filter
def dict_get(d, key):
    """Safely get a dictionary value by key"""
    return d.get(key, [])
