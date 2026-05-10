from django.urls import path, include
from django.shortcuts import render
from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from accounts import views as accounts_views
from accounts.views import profile_view

def home(request):
    return render(request, 'accounts/home.html')

urlpatterns = [
    path('', home, name='home'),
    path('admin/', admin.site.urls),
    path('auth/', include('social_django.urls', namespace='social')),
    path('login/', accounts_views.login_view, name='login'),
    path('logout/', accounts_views.logout_view, name='logout'),
    path('', include('accounts.urls')),
    path("profile/", profile_view, name="profile"),
    path('user-admin/', accounts_views.user_list, name='user_list'),
    path('user-admin/membership/<int:membership_id>/update/', 
        accounts_views.update_membership_role, 
        name='update_membership_role'),
    ] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    