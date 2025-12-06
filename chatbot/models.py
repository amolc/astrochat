from django.db import models
from django.conf import settings
from django.utils import timezone
import uuid

class QuestionBank(models.Model):
    """Model for storing question-answer pairs for quick retrieval"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    question = models.TextField(help_text="The question text")
    answer = models.TextField(help_text="The answer to the question")
    category = models.CharField(max_length=100, blank=True, help_text="Question category")
    tags = models.CharField(max_length=255, blank=True, help_text="Comma-separated tags")
    positive_feedback = models.IntegerField(default=0, help_text="Count of positive feedback")
    negative_feedback = models.IntegerField(default=0, help_text="Count of negative feedback")
    vector_id = models.CharField(max_length=100, blank=True, help_text="ID in the vector database")
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Question Bank Entry"
        verbose_name_plural = "Question Bank Entries"
        indexes = [
            models.Index(fields=['category']),
        ]
    
    def __str__(self):
        return f"{self.question[:50]}..."

class Product(models.Model):
    """Model for storing IvySweets product information"""
    PRODUCT_CATEGORIES = [
        ('hair', 'Hair Care'),
        ('skin', 'Skin Care'),
        ('energy', 'Energy & Vitality'),
        ('sleep', 'Sleep & Relaxation'),
        ('immune', 'Immune Support'),
        ('stress', 'Stress Relief'),
        ('fitness', 'Fitness & Protein'),
        ('kids', 'Kids Vitamins'),
        ('tan', 'Tanning'),
        ('general', 'General Health'),
    ]
    
    PRODUCT_BRANDS = [
        ('ivybears', 'IvyBears'),
        ('ivysweets', 'IvySweets'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200, help_text="Product name")
    brand = models.CharField(max_length=20, choices=PRODUCT_BRANDS, default='ivysweets')
    category = models.CharField(max_length=20, choices=PRODUCT_CATEGORIES, help_text="Product category")
    description = models.TextField(blank=True, help_text="Product description")
    short_description = models.CharField(max_length=500, blank=True, help_text="Brief product description")
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, help_text="Product price")
    currency = models.CharField(max_length=3, default='EUR', help_text="Currency code")
    product_url = models.URLField(blank=True, help_text="Product page URL")
    image_url = models.URLField(blank=True, help_text="Product image URL")
    ingredients = models.TextField(blank=True, help_text="Product ingredients")
    benefits = models.TextField(blank=True, help_text="Product benefits")
    usage_instructions = models.TextField(blank=True, help_text="How to use the product")
    is_active = models.BooleanField(default=True, help_text="Is product active/available")
    is_vegan = models.BooleanField(default=True, help_text="Is product vegan")
    is_gluten_free = models.BooleanField(default=True, help_text="Is product gluten-free")
    made_in_germany = models.BooleanField(default=True, help_text="Made in Germany")
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
        indexes = [
            models.Index(fields=['brand', 'category']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return f"{self.brand.title()} - {self.name}"

class ProductKeyword(models.Model):
    """Model for storing product keywords for better search and recommendations"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='keywords')
    keyword = models.CharField(max_length=100, help_text="Keyword for product matching")
    weight = models.PositiveIntegerField(default=1, help_text="Keyword importance weight")
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        unique_together = ['product', 'keyword']
        indexes = [
            models.Index(fields=['keyword']),
        ]
    
    def __str__(self):
        return f"{self.product.name} - {self.keyword}"

# ChatMessage and MessageFeedback models removed - data is now stored in vector database
