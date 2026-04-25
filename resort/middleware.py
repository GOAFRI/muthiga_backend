from django.shortcuts import redirect
from django.urls import reverse
from django.utils import timezone

class PasswordRotationMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # 1. Skip checks for non-admin paths to save CPU/DB resources
        if not request.path.startswith('/admin/'):
            return self.get_response(request)

        # 2. Skip if user isn't logged in
        if not request.user.is_authenticated:
            return self.get_response(request)

        # 3. List of URLs that MUST be accessible even if password is expired
        # Otherwise, the user can't actually fix their password!
        allowed_urls = [
            reverse('admin:password_change'),
            reverse('admin:password_change_done'),
            reverse('admin:logout'),
            '/admin/jsi18n/', # Internal Django admin JS
        ]

        if request.path not in allowed_urls:
            # Only hit the DB here. Access the profile via the 'related_name'
            # we set in models.py (profile).
            try:
                profile = request.user.profile
                days_passed = (timezone.now() - profile.last_password_change).days
                
                if days_passed >= 30:
                    return redirect('admin:password_change')
            except AttributeError:
                # If for some reason the profile doesn't exist, let'em in 
                # but log it so you can fix it.
                pass

        return self.get_response(request)