from import_export.admin import ImportExportModelAdmin
from import_export import resources
from django.contrib import admin
from matplotlib.dates import SA
from application.models import *
title: str = "Voice Biometric Identification"
admin.site.index_title = title
admin.site.site_title = title
admin.site.site_header = title


class BookResource(resources.ModelResource):

    class Meta:
        model = Questionaire


class ScanResource(resources.ModelResource):

    class Meta:
        model = Scan


class AAResource(resources.ModelResource):

    class Meta:
        model = AcousticAnalysis


class SampleResource(resources.ModelResource):

    class Meta:
        model = Sample


@admin.register(Scan)
class BookAdmin(ImportExportModelAdmin):
    resource_classes = [ScanResource]


@admin.register(AcousticAnalysis)
class AAAdmin(ImportExportModelAdmin):
    resource_classes = [AAResource]


@admin.register(Sample)
class SampleAdmin(ImportExportModelAdmin):
    resource_classes = [SampleResource]


@admin.register(Questionaire)
class QuestionaireAdmin(ImportExportModelAdmin):
    resource_classes = [BookResource]
