from django import template
import math

register = template.Library()


@register.filter
def reading_time(text):
    if not text:
        return "1 min read"

    word_count = len(text.split())
    reading_time_min = math.ceil(word_count / 200)

    if reading_time_min == 0:
        return "Less than 1 min read"
    elif reading_time_min == 1:
        return "1 min read"
    else:
        return f"{reading_time_min} min read"