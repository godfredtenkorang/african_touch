from django.http import JsonResponse
from django.shortcuts import render, redirect

from mysite.forms import BlogCommentForm
from .models import Contact, GalleryImage, Team, Blog, BlogComment, Pricing, Testimonial, Service, ServiceStyle, ServiceGalleryImage, PricingCategory
from django.views.generic import ListView
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.db.models import Q

# Create your views here.
def index(request):
    return render(request, 'mysite/index.html')

def about(request):
    teams = Team.objects.filter(is_active=True)[:4]
    context = {
        'teams': teams,
        'title': 'About Us',
    }
    return render(request, 'mysite/about.html', context)

def blog(request):
    """Blog page view"""
    blogs_posts = Blog.objects.filter(is_published=True)
    
    # Search functionality
    search_query = request.GET.get('search')
    if search_query:
        posts = posts.filter(
            Q(title__icontains=search_query) | 
            Q(content__icontains=search_query) |
            Q(tags__icontains=search_query)
        )
        
    paginator = Paginator(blogs_posts, 6)  # Show 6 blogs per page
    page = request.GET.get('page', 1)

    
    try:
        posts = paginator.page(page)
    except PageNotAnInteger:
        posts = paginator.page(1)
    except EmptyPage:
        posts = paginator.page(paginator.num_pages)
        
        
    context = {
        'posts': posts,
        'title': 'Blog',
    }
    return render(request, 'mysite/blog.html', context)

def blog_single(request, slug):
    """Single blog post view"""
    blog_post = Blog.objects.filter(slug=slug, is_published=True).first()
    comments = blog_post.comments.filter(is_approved=True) if blog_post else []

    if request.method == 'POST':
        form = BlogCommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.blog = blog_post
            comment.save()
            messages.success(request, "Your comment has been submitted and is awaiting approval.")
            return redirect('blog_single', slug=slug)
        
    else:
        form = BlogCommentForm()
        
    # Get recent posts for sidebar (excluding the current post)
    recent_posts = Blog.objects.filter(is_published=True).exclude(slug=slug).order_by('-published_at')[:5]
    
    # Get tags for sidebar
    tags = []
    if blog_post.tags:
        tags = blog_post.get_tags_list()
        
    context = {
        'blog': blog_post,
        'comments': comments,
        'form': form,
        'recent_posts': recent_posts,
        'tags': tags,
        'title': blog_post.title if blog_post else 'Blog Post',
    }
    
    
    return render(request, 'mysite/blog-single.html', context)

def contact(request):
    if request.method == 'POST':
        name = request.POST['name']
        email = request.POST['email']
        phone = request.POST['phone']
        message = request.POST['message']
        
        contact = Contact(name=name, email=email, phone=phone, message=message)
        contact.save()
        return redirect('contact')  # Redirect to the contact page after submission
        
    return render(request, 'mysite/contact.html')

def gallery(request):
    """Gallery page view with all images"""
    images = GalleryImage.objects.filter(is_active=True).order_by('-uploaded_at')
    context = {
        'images': images,
        'title': 'Gallery',
    }
    return render(request, 'mysite/gallery.html', context)


@staff_member_required
def bulk_upload_gallery(request):
    if request.method == 'POST':
        files = request.FILES.getlist('images')
        for file in files:
            GalleryImage.objects.create(
                image=file,
                caption=file.name,
                is_active=True
            )
        messages.success(request, f'Successfully uploaded {len(files)} images')
        return redirect('mysite:gallery')
    
    return render(request, 'mysite/bulk_upload.html')

def pricing(request):
    """Pricing page view using PriceCategory and pricing models"""
    # Get all pricing category eith their items
    categories = PricingCategory.objects.all()
    
    # Organize pricing items by category
    categorized_pricing = {}
    for category in categories:
        items = category.items.all() # Using the related_name 'items'
        if items.exists():
            categorized_pricing[category.name] = items
    context = {
        'categorized_pricing': categorized_pricing,
        'title': 'Pricing',
    }
    return render(request, 'mysite/pricing.html', context)

def services(request):
    """
    Overview page: pricing grouped by category (Haircut/Shave/Facial/Package)
    plus the small services grid (Haircuts/Beard/Shaving/Razor Blade).
    """
    pricing_categories = PricingCategory.objects.prefetch_related("items")
    service_list = Service.objects.filter(is_active=True)
    
    context = {
        'pricing_categories': pricing_categories,
        'services': service_list,
        'title': 'Services'
    }
    return render(request, 'mysite/services.html', context)

def service_single(request):
    return render(request, 'mysite/service-single.html')

def team(request):
    """Team page view"""
    teams = Team.objects.filter(is_active=True)
    context = {
        'teams': teams,
        'title': 'Our Team',
    }
    return render(request, 'mysite/team.html', context)

def testimonials(request):
    """Testimonials page view"""
    testimonials = Testimonial.objects.filter(is_approved=True)
    paginator = Paginator(testimonials, 6)  # Show 6 testimonials per page
    page = request.GET.get('page', 1)
    
    try:
        testimonials_page = paginator.page(page)
    except PageNotAnInteger:
        testimonials_page = paginator.page(1)
    except EmptyPage:
        testimonials_page = paginator.page(paginator.num_pages)
    
    
    context = {
        'testimonials': testimonials_page,
        'title': 'Testimonials',
    }
    return render(request, 'mysite/testimonials.html', context)


def load_more_testimonials(request):
    """Load more testimonials via AJAX"""
    page = request.GET.get('page', 1)
    testimonials = Testimonial.objects.filter(is_approved=True)
    paginator = Paginator(testimonials, 6)
    
    try:
        testimonials_page = paginator.page(page)
    except (PageNotAnInteger, EmptyPage):
        return JsonResponse({'html': '', 'has_next': False})
    
    context = {'testimonials': testimonials_page}
    html = render(request, 'mysite/testimonials_load.html', context).content.decode('utf-8')
    
    return JsonResponse({
        'html': html,
        'has_next': testimonials_page.has_next(),
        'next_page': testimonials_page.next_page_number() if testimonials_page.has_next() else None,
    })