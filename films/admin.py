from django.contrib import admin
from .models import Language, Film, Representation

# Register your models here.

# add, edit and view these records through the admin site
admin.site.register(Language)
admin.site.register(Film)
admin.site.register(Representation)
