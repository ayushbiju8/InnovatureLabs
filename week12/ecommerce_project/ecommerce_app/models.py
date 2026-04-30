from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

# Create your models here.

class Category(models.Model):
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self):
        return self.name

class Product(models.Model):
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    description = models.TextField()
    stock = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name
    
class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1, validators=[MinValueValidator(1),MaxValueValidator(99)])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        super().clean()
        if self.product_id and self.quantity is not None:
            if self.quantity > self.product.stock:
                raise ValidationError(f"Quantity ({self.quantity}) exceeds available stock ({self.product.stock}).")

import os
from django.core.exceptions import ValidationError
from io import BytesIO
from django.core.files.base import ContentFile
from PIL import Image

def validate_image_extension_and_size(value):
    ext = os.path.splitext(value.name)[1]
    valid_extensions = ['.jpg', '.jpeg', '.png']
    if not ext.lower() in valid_extensions:
        raise ValidationError('Unsupported file extension. Only JPG, JPEG, and PNG are allowed.')
    if value.size > 5 * 1024 * 1024:
        raise ValidationError('File size too large. Maximum size is 5MB.')

class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='product_images/', validators=[validate_image_extension_and_size])
    thumbnail = models.ImageField(upload_to='product_thumbnails/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):   # Thumbnail Generation
        if not self.id and self.image: # Check if it is new and exists
            img = Image.open(self.image)
            if img.mode != 'RGB':  
                img = img.convert('RGB')  # JPEG only supports RGB
            img.thumbnail((200, 200), Image.Resampling.LANCZOS)
            
            thumb_io = BytesIO()
            img.save(thumb_io, format='JPEG', quality=85)  # Converts image → JPEG
            
            thumb_name = f"thumb_{self.image.name}"
            # Ensure it has .jpg extension
            if not thumb_name.lower().endswith('.jpg'):
                thumb_namebase = os.path.splitext(thumb_name)[0]
                thumb_name = os.path.basename(thumb_namebase) + '.jpg'
            else:
                thumb_name = os.path.basename(thumb_name)
                
            self.thumbnail.save(thumb_name, ContentFile(thumb_io.getvalue()), save=False)

        super().save(*args, **kwargs)


