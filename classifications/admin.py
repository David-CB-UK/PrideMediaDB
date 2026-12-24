
from django.contrib import admin
from .models import (
    ClassificationAuthority,
    Classification,
    FilmClassification,
    ContentDescriptor,
    ClassificationAdvice,
)


@admin.register(ClassificationAuthority)
class ClassificationAuthorityAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'website')
    search_fields = ('name', 'code')


@admin.register(Classification)
class ClassificationAdmin(admin.ModelAdmin):
    list_display = ('code', 'authority', 'is_historical')
    list_filter = ('authority', 'is_historical')
    search_fields = ('code', 'description')


@admin.register(FilmClassification)
class FilmClassificationAdmin(admin.ModelAdmin):
    list_display = ('film', 'authority', 'classification', 'status', 'verified')
    list_filter = ('authority', 'status', 'verified')
    search_fields = ('film__title', 'notes', 'source')


@admin.register(ContentDescriptor)
class ContentDescriptorAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name', 'description')


@admin.register(ClassificationAdvice)
class ClassificationAdviceAdmin(admin.ModelAdmin):
    list_display = ('film_classification', 'descriptor', 'verified')
    list_filter = ('descriptor', 'verified')
    search_fields = ('film_classification__film__title', 'advice', 'source')
