import re
from django import template

register = template.Library()

@register.filter
def boldify(value):
    value = value.replace('\n', '<br>')
    return re.sub(r'(<strong>.*?</strong>)', r'\1', value)
