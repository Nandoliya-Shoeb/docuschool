from django import template

register = template.Library()

@register.filter(name='dict_key')
def dict_key(d, key):
    """Returns the value of a dictionary for a given key."""
    if d and key in d:
        return d[key]
    return key
