from django.contrib import admin

from .models import BusinessProfile, FieldDefinition, PakkaRecord, PakkaRevision

admin.site.register(BusinessProfile)
admin.site.register(FieldDefinition)
admin.site.register(PakkaRecord)
admin.site.register(PakkaRevision)
