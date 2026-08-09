from django.core.management.base import BaseCommand
from django.core.files import File
from mysite.models import GalleryImage
import os
from django.conf import settings

class Command(BaseCommand):
    help = 'Upload gallery images from a directory'

    def add_arguments(self, parser):
        parser.add_argument('directory', type=str, help='Directory containing images')

    def handle(self, *args, **options):
        directory = options['directory']
        
        if not os.path.exists(directory):
            self.stdout.write(self.style.ERROR(f'Directory {directory} does not exist'))
            return
        
        image_files = [f for f in os.listdir(directory) 
                      if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp'))]
        
        if not image_files:
            self.stdout.write(self.style.WARNING('No image files found in directory'))
            return
        
        for image_file in image_files:
            image_path = os.path.join(directory, image_file)
            with open(image_path, 'rb') as f:
                image = GalleryImage(
                    caption=f"Gallery image - {image_file}",
                    is_active=True
                )
                image.image.save(image_file, File(f), save=True)
                self.stdout.write(self.style.SUCCESS(f'Uploaded: {image_file}'))
        
        self.stdout.write(self.style.SUCCESS(f'Successfully uploaded {len(image_files)} images'))