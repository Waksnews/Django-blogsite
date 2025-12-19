from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from .models import Post


def get_related_posts(post, num_suggestions=4):
    all_posts = Post.objects.exclude(id=post.id).filter(published=True)

    if not all_posts:
        return []

    # Prepare text data for similarity comparison
    documents = []
    for p in all_posts:
        tag_text = ' '.join([tag.name for tag in p.tags.all()])
        category_text = ' '.join([cat.name for cat in p.categories.all()])
        documents.append(f"{p.title} {p.description} {tag_text} {category_text}")

    current_post_tags = ' '.join([tag.name for tag in post.tags.all()])
    current_post_categories = ' '.join([cat.name for cat in post.categories.all()])
    current_doc = f"{post.title} {post.description} {current_post_tags} {current_post_categories}"
    documents.insert(0, current_doc)

    # Calculate TF-IDF and cosine similarity
    try:
        vectorizer = TfidfVectorizer(stop_words='english', max_features=5000)
        tfidf_matrix = vectorizer.fit_transform(documents)

        cosine_similarities = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()

        # Get indices of most similar posts
        related_indices = cosine_similarities.argsort()[-num_suggestions:][::-1]

        related_posts = []
        for idx in related_indices:
            if cosine_similarities[idx] > 0.1:  # Minimum similarity threshold
                related_posts.append(all_posts[idx])

        return related_posts
    except:
        # Fallback: return latest posts if similarity calculation fails
        return all_posts.order_by('-created_at')[:num_suggestions]


def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip