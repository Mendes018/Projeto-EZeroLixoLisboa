from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, CollectionPoint, WasteCategory, ContactMessage

admin.site.register(User, UserAdmin)
admin.site.register(CollectionPoint)
admin.site.register(WasteCategory)
admin.site.register(ContactMessage)