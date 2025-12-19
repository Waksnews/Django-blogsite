from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Count
from django.core.paginator import Paginator
from .models import Post, Comment, Like, Category, ViewCount
from .forms import PostForm, CommentForm
from .utils import get_related_posts, get_client_ip
import json


def home(request):
    featured_posts = Post.objects.filter(featured=True, published=True)[:3]
    recent_posts = Post.objects.filter(published=True).order_by('-created_at')[:6]
    popular_posts = Post.objects.filter(published=True).annotate(
        like_count=Count('like')
    ).order_by('-like_count', '-views')[:4]

    categories = Category.objects.annotate(post_count=Count('post'))

    context = {
        'featured_posts': featured_posts,
        'recent_posts': recent_posts,
        'popular_posts': popular_posts,
        'categories': categories,
    }
    return render(request, 'blog/home.html', context)


def post_list(request):
    posts = Post.objects.filter(published=True).order_by('-created_at')

    # Search functionality
    query = request.GET.get('q')
    if query:
        posts = posts.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(content__icontains=query) |
            Q(tags__name__icontains=query) |
            Q(categories__name__icontains=query)
        ).distinct()

    # Category filter
    category_slug = request.GET.get('category')
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        posts = posts.filter(categories=category)

    # Pagination
    paginator = Paginator(posts, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categories = Category.objects.annotate(post_count=Count('post'))

    context = {
        'page_obj': page_obj,
        'categories': categories,
        'query': query,
        'category_slug': category_slug,
    }
    return render(request, 'blog/post_list.html', context)


def post_detail(request, slug):
    post = get_object_or_404(Post, slug=slug, published=True)

    # Track view count
    if request.user.is_authenticated:
        user_ip = get_client_ip(request)
        session_key = request.session.session_key

        if not ViewCount.objects.filter(
                post=post,
                ip_address=user_ip,
                session=session_key
        ).exists():
            ViewCount.objects.create(
                post=post,
                ip_address=user_ip,
                session=session_key
            )
            post.views += 1
            post.save()

    comments = post.comment_set.filter(active=True).order_by('-created_at')
    related_posts = get_related_posts(post)

    # Check if user liked the post
    user_liked = False
    if request.user.is_authenticated:
        user_liked = Like.objects.filter(post=post, user=request.user).exists()

    if request.method == 'POST' and request.user.is_authenticated:
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.post = post
            comment.user = request.user
            comment.save()
            messages.success(request, 'Your comment has been added!')
            return redirect('post_detail', slug=post.slug)
    else:
        comment_form = CommentForm()

    context = {
        'post': post,
        'comments': comments,
        'comment_form': comment_form,
        'related_posts': related_posts,
        'user_liked': user_liked,
    }
    return render(request, 'blog/post_detail.html', context)


@login_required
def create_post(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user

            # Generate slug from title
            from django.utils.text import slugify
            post.slug = slugify(post.title)

            # Ensure slug is unique
            original_slug = post.slug
            counter = 1
            while Post.objects.filter(slug=post.slug).exists():
                post.slug = f"{original_slug}-{counter}"
                counter += 1

            post.save()
            form.save_m2m()  # Save many-to-many relationships
            messages.success(request, 'Your post has been created successfully!')
            return redirect('post_detail', slug=post.slug)
    else:
        form = PostForm()

    context = {'form': form}
    return render(request, 'blog/post_form.html', context)


@login_required
def edit_post(request, slug):
    post = get_object_or_404(Post, slug=slug, author=request.user)

    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your post has been updated successfully!')
            return redirect('post_detail', slug=post.slug)
    else:
        form = PostForm(instance=post)

    context = {'form': form, 'post': post}
    return render(request, 'blog/post_form.html', context)


@login_required
def delete_post(request, slug):
    post = get_object_or_404(Post, slug=slug, author=request.user)

    if request.method == 'POST':
        post.delete()
        messages.success(request, 'Your post has been deleted successfully!')
        return redirect('home')

    context = {'post': post}
    return render(request, 'blog/post_confirm_delete.html', context)


@login_required
def like_post(request, slug):
    post = get_object_or_404(Post, slug=slug)

    if request.method == 'POST':
        like, created = Like.objects.get_or_create(post=post, user=request.user)

        if not created:
            like.delete()
            liked = False
        else:
            liked = True

        like_count = post.like_count()

        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'liked': liked,
                'like_count': like_count
            })

    return redirect('post_detail', slug=post.slug)


def category_posts(request, slug):
    category = get_object_or_404(Category, slug=slug)
    posts = Post.objects.filter(categories=category, published=True).order_by('-created_at')

    paginator = Paginator(posts, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'category': category,
        'page_obj': page_obj,
    }
    return render(request, 'blog/category_posts.html', context)