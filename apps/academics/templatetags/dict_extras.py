"""
EduPrime SMS - Custom Template Filter for dict lookups
Usage: {{ my_dict|get_item:key }}
Developer: ElgonNova Tech Solutions
"""
from django import template

register = template.Library()


@register.filter
def get_item(dictionary, key):
    """Retrieve a value from a dict by key in templates.
    Handles both string and integer keys, returns None if missing."""
    if dictionary is None:
        return None
    # Try the key as-is first (covers int keys like period numbers)
    try:
        val = dictionary.get(key)
        if val is not None:
            return val
    except (AttributeError, TypeError):
        pass
    # Try converting string key to int (template passes strings for numeric keys)
    try:
        return dictionary.get(int(key))
    except (ValueError, TypeError):
        pass
    return None