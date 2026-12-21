from django.contrib import admin
from .models import Language, Country, Film, Collection, CollectionMembership

# Register Language and Country so they can be managed independently
# through the Django administration site.
admin.site.register(Language)
admin.site.register(Country)


class CollectionFilter(admin.SimpleListFilter):
    """Filter Films by their Kometa collection memberships."""

    title = "collection"
    parameter_name = "collection"

    def lookups(self, request, model_admin):
        """Provide available collections, excluding the master collection."""

        return Collection.objects.exclude(
            name="LGBTQ+ Collection"
        ).order_by("name").values_list("pk", "name")

    def queryset(self, request, queryset):
        """Return Films belonging to the selected collection."""

        if self.value():
            return queryset.filter(
                collection_memberships__collection__pk=self.value()
            ).distinct()

        return queryset


# Customise the Film administration interface.
@admin.register(Film)
class FilmAdmin(admin.ModelAdmin):

    # Display these fields as columns in the Film list.
    list_display = (
        "title",
        "release_year",
        "original_language",
        "needs_enrichment",
        "display_representations",
        "display_collections",
    )

    # Allow administrators to filter Films by their metadata,
    # representation categories and enrichment status.
    list_filter = (
        "representations",
        CollectionFilter,
        "needs_enrichment",
        "release_year",
        "countries",
        "original_language",
    )

    # Provide a search box for finding Films by title or IMDb ID.
    search_fields = (
        "title",
        "imdb_id",
    )

    # Use horizontal selectors to make many-to-many relationships
    # easier to manage when adding or editing a Film.
    filter_horizontal = (
        "countries",
        "representations",
    )

    # Display a Film's associated representations in the list.
    def display_representations(self, obj):
        return ", ".join(
            representation.code
            for representation in obj.representations.all()
        )

    # Display the Film's associated collections, excluding the master collection.
    def display_collections(self, obj):
        return ", ".join(
            membership.collection.name
            for membership in obj.collection_memberships
            .exclude(collection__name="LGBTQ+ Collection")
            .select_related("collection")
        )

    # Set the column heading displayed in Django Admin.
    display_collections.short_description = "Collections"

    # Set the column heading displayed in Django Admin.
    display_representations.short_description = "Representations"


# Customise the CollectionMembership administration interface.
@admin.register(CollectionMembership)
class CollectionMembershipAdmin(admin.ModelAdmin):

    # Display the Film, Collection and checking information.
    list_display = (
        "film",
        "collection",
        "position",
        "kometa_managed",
        "needs_review",
        "removed_from_kometa_at",
    )

    # Allow administrators to find memberships requiring review.
    list_filter = (
        "needs_review",
        "kometa_managed",
        "collection",
    )

    # Allow memberships to be found using Film and Collection names.
    search_fields = (
        "film__title",
        "film__imdb_id",
        "collection__name",
    )