from django.db.models import Count
from .models import Category

def categories_processor(request):
    categories = Category.objects.annotate(post_count=Count('post'))
    return {'categories': categories}