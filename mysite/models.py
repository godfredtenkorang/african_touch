from django.db import models
from django.utils.text import slugify
from django.urls import reverse
from django.utils import timezone
from django.contrib.auth.models import User


class Contact(models.Model):
    name    = models.CharField(max_length=100)
    email   = models.EmailField()
    phone   = models.CharField(max_length=20)
    message = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.email}"
    
    
class GalleryImage(models.Model):
    image = models.ImageField(upload_to='gallery/', help_text="Upload gallery image")
    caption = models.CharField(max_length=200, blank=True, help_text="Optional caption")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    featured = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-uploaded_at']
        verbose_name = "Gallery Image"
        verbose_name_plural = "Gallery Images"
    
    def __str__(self):
        return self.caption or f"Gallery Image #{self.pk}"
    
    def get_image_url(self):
        return self.image.url if self.image else None
    
    
class Team(models.Model):
    name = models.CharField(max_length=100)
    position = models.CharField(max_length=100, blank=True)
    bio = models.TextField()
    image = models.ImageField(upload_to='team/', blank=True, null=True)
    facebook = models.URLField(blank=True, null=True)
    twitter = models.URLField(blank=True, null=True)
    instagram = models.URLField(blank=True, null=True)
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', 'name']
        verbose_name_plural = "Team"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('team_detail', args=[str(self.id)])
    
class Blog(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, max_length=200)
    content = models.TextField()
    excerpt = models.TextField(max_length=300, blank=True)
    image = models.ImageField(upload_to='blog/', blank=True, null=True)
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='blog_posts')
    tags = models.CharField(max_length=200, blank=True, help_text="Comma separated tags")
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-published_at']
        verbose_name_plural = "Blogs"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('blog_single', args=[str(self.slug)])

    def get_tags_list(self):
        return [tag.strip() for tag in self.tags.split(',') if tag.strip()]


class BlogComment(models.Model):
    blog = models.ForeignKey(Blog, on_delete=models.CASCADE, related_name='comments')
    name = models.CharField(max_length=100)
    email = models.EmailField()
    content = models.TextField()
    is_approved = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "Blog Comments"

    def __str__(self):
        return f"Comment by {self.name} on {self.blog.title}"
    
class PricingCategory(models.Model):
    """Groups pricing items, e.g. Haircut, Shave, Facial, Package."""
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=110, unique=True, blank=True)
    order = models.PositiveIntegerField(default=0)
 
    class Meta:
        verbose_name_plural = "Pricing categories"
        ordering = ["order", "name"]
 
    def __str__(self):
        return self.name
 
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

class Pricing(models.Model):
    """A single priced line item, e.g. 'Regular Haircut - $37'."""
    category = models.ForeignKey(PricingCategory, related_name="items", on_delete=models.CASCADE)
    name = models.CharField(max_length=150)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    order = models.PositiveIntegerField(default=0)
 
    class Meta:
        verbose_name_plural = "Pricing"
        ordering = ["category__order", "order", "name"]
 
    def __str__(self):
        return f"{self.name} - ${self.price}"
    
class Testimonial(models.Model):
    name = models.CharField(max_length=100)
    position = models.CharField(max_length=100, blank=True)
    content = models.TextField()
    image = models.ImageField(upload_to='testimonials/', blank=True, null=True)
    rating = models.IntegerField(default=5, choices=[(1, '1'), (2, '2'), (3, '3'), (4, '4'), (5, '5')])
    is_approved = models.BooleanField(default=True)
    order = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', '-created_at']
        verbose_name_plural = "Testimonials"

    def __str__(self):
        return f"{self.name} - {self.rating}★"
    
    
# ---------------------------------------------------------------------
# SERVICE  (drives the "Haircuts / Beard / Shaving / Razor Blade" grid
# on services.html and the individual service-single.html page)
# ---------------------------------------------------------------------
 
class Service(models.Model):
    title = models.CharField(max_length=150)
    slug = models.SlugField(max_length=160, unique=True, blank=True)
    short_description = models.CharField(
        max_length=255, blank=True,
        help_text="Shown on the small services grid card"
    )
    thumbnail = models.ImageField(upload_to="services/thumbnails/")
    hero_image = models.ImageField(
        upload_to="services/hero/", blank=True, null=True
    )
    intro_heading = models.CharField(max_length=255, blank=True)
    intro_paragraph_1 = models.TextField(blank=True)
    intro_paragraph_2 = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
 
    class Meta:
        ordering = ["order", "title"]
 
    def __str__(self):
        return self.title
 
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)
 
    def get_absolute_url(self):
        return reverse("service_detail", kwargs={"slug": self.slug})
 
 
class ServiceStyle(models.Model):
    """The scrolling marquee tags under a service, e.g. Slickback, Pompadour."""
    service = models.ForeignKey(
        Service, related_name="styles", on_delete=models.CASCADE
    )
    name = models.CharField(max_length=100)
    order = models.PositiveIntegerField(default=0)
 
    class Meta:
        ordering = ["order"]
 
    def __str__(self):
        return self.name
 
 
class ServiceGalleryImage(models.Model):
    """The 'Hair Styles' image gallery grid under a service."""
    service = models.ForeignKey(
        Service, related_name="gallery_images", on_delete=models.CASCADE
    )
    title = models.CharField(max_length=150)
    image = models.ImageField(upload_to="services/gallery/")
    order = models.PositiveIntegerField(default=0)
 
    class Meta:
        ordering = ["order"]
 
    def __str__(self):
        return f"{self.service.title} - {self.title}"
    