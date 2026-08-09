from django.contrib import admin
from django.utils.html import format_html
from .models import Contact, GalleryImage, Team, Blog, BlogComment, Pricing, Testimonial, PricingCategory, Service, ServiceGalleryImage, ServiceStyle

# Register your models here.
admin.site.register(Contact)

@admin.register(GalleryImage)
class GalleryImageAdmin(admin.ModelAdmin):
    list_display = ['id', 'preview_image', 'caption', 'uploaded_at', 'is_active', 'featured']
    list_filter = ['is_active', 'featured', 'uploaded_at']
    search_fields = ['caption']
    readonly_fields = ['uploaded_at', 'preview_image_large']
    list_editable = ['is_active', 'featured']
    
    fieldsets = (
        ('Image Information', {
            'fields': ('image', 'caption', 'is_active', 'featured')
        }),
        ('Metadata', {
            'fields': ('uploaded_at', 'preview_image_large'),
            'classes': ('collapse',)
        }),
    )
    
    def preview_image(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="width: 50px; height: 50px; object-fit: cover; border-radius: 5px;" />',
                obj.image.url
            )
        return "No image"
    preview_image.short_description = 'Preview'
    
    def preview_image_large(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-width: 300px; max-height: 300px;" />',
                obj.image.url
            )
        return "No image"
    preview_image_large.short_description = 'Image Preview'
    
@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ['name', 'position', 'order', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'position', 'bio']
    ordering = ['order', 'name']
    list_editable = ['order', 'is_active']
    

@admin.register(Blog)
class BlogAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'is_published', 'published_at', 'created_at']
    list_filter = ['is_published', 'author', 'published_at']
    search_fields = ['title', 'content', 'tags']
    prepopulated_fields = {'slug': ('title',)}
    date_hierarchy = 'published_at'


@admin.register(BlogComment)
class BlogCommentAdmin(admin.ModelAdmin):
    list_display = ['name', 'blog', 'is_approved', 'created_at']
    list_filter = ['is_approved', 'created_at']
    search_fields = ['name', 'email', 'content']
    
class PricingInline(admin.TabularInline):
    model = Pricing
    extra = 1
    fields = ['name', 'price', 'order']
    ordering = ['order', 'name']

@admin.register(PricingCategory)
class PricingCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'item_count', 'order']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name']
    ordering = ['order', 'name']
    inlines = [PricingInline]
    
    def item_count(self, obj):
        return obj.items.count()
    item_count.short_description = 'Items'

@admin.register(Pricing)
class PricingAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'order']
    list_filter = ['category']
    search_fields = ['name', 'category__name']
    ordering = ['category__order', 'order', 'name']
    list_editable = ['price', 'order']
    

@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ['name', 'position', 'is_approved']
    list_filter = ['is_approved']
    search_fields = ['name', 'position', 'content']
    
admin.site.register(Service)
admin.site.register(ServiceGalleryImage)
admin.site.register(ServiceStyle)