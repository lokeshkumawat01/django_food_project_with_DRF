from django.db import models
from django.urls import reverse
from django.contrib.auth.models import User
from .managers import ItemManager
from django.utils import timezone
# Create your models here.

class Item(models.Model):
    user_name = models.ForeignKey(User, on_delete=models.CASCADE, default=1) 
    item_name = models.CharField(max_length=100, db_index=True)
    item_description = models.CharField()
    item_price = models.DecimalField(max_digits=6, decimal_places=2, db_index=True)
    item_image = models.ImageField(upload_to='item_images/', blank=True, null=True)
    is_availabel = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes =[
            models.Index(fields=['user_name','item_price']),
        ]

    def __str__(self):
        return self.item_name + ":" + str(self.item_price)
    
    def get_absolute_url(self):
        return reverse('myapp:index')
    
    def delete(self,using=None, keep_parents = False):
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save()

    
    objects = ItemManager()
    all_objects = models.Manager()

class Category(models.Model):
    name = models.CharField(max_length=100)
    added_on = models.DateField(auto_now=True)
    def __str__(self):
        return self.name
    

class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    items = models.ManyToManyField(Item, related_name='orders')


    def __str__(self):
        return f"Order {self.id} by {self.user.username}"