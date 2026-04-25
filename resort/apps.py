# resort/apps.py
from django.apps import AppConfig

class ResortConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'resort'
    
    def ready(self):
        # Importing signals here ensures they are ready 
        # the moment the server starts.
        import resort.signals