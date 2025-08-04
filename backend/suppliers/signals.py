# suppliers/apps.py
from django.apps import AppConfig

class AppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'app'

    def ready(self):
        # Is line se Django ko bataya ja raha hai ke is app ke signals ko load karo
        import suppliers.models