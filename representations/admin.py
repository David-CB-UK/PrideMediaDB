from django.contrib import admin
from .models import Representation


# Register Representation so records can be managed
# through the Django administration site.
@admin.register(Representation)
class RepresentationAdmin(admin.ModelAdmin):

    # Display these fields as columns in the Representation list.
    list_display = (
        "name",
        "code",
        "category",
        "flag_name",
        "flag_image",
    )

    # Allow administrators to filter representations by category.
    list_filter = (
        "category",
    )

    # Allow representations to be searched by name, code or definition.
    search_fields = (
        "name",
        "code",
        "definition",
    )
