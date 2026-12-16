from django.contrib import admin
from .models import Representation

# Register your models here.

# Register the Representation model so it can be managed through the admin site.
admin.site.register(Representation)