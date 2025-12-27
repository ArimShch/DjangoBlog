from django import template

from ..models import Post 

register = template.Library()

# Тэг получающий все параметры кроме page для пагинации
@register.simple_tag(takes_context=True)
def all_params_url(context, page_n=None):
    request = context['request']
    params = request.GET
    str_params = []

    if page_n:
        str_params.append(f'page={page_n}')
    for param, val in params.items():
        if param == 'page':
            continue
        str_params.append(f'{param}={"+".join(val.split())}')

    return "?" + "&".join(str_params)