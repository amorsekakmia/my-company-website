# myproject/urls.py
from django.contrib import admin
from django.urls import path, include # 'include' lets us reference other URL files

urlpatterns = [
    path('admin/', admin.site.urls),

    # This tells Django: "For any request that comes to the root URL (''),
    # hand it off to the 'pages.urls' file to see if it finds a match there."
    path('', include('pages.urls')),

    # Payment app URLs - temporarily commented out
    # path('payments/', include('payments.urls')),

    # This is a powerful shortcut. It automatically activates all of Django's
    # built-in authentication URLs under the '/accounts/' path.
    # This includes:
    # /accounts/login/
    # /accounts/logout/
    # /accounts/password_change/
    # and more!
    path('accounts/', include('django.contrib.auth.urls')),
]
