from django.contrib import admin
from .models import Profile, CIO, Membership,Message

@admin.register(Profile) 
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role']
    list_editable = ['role']
admin.site.register(CIO)
admin.site.register(Membership)
admin.site.register(Message)