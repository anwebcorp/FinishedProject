# suppliers/apps.py
from django.apps import AppConfig

class SuppliersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'suppliers'

    def ready(self):
        # Yeh line sahi hai, kyunke signals isi app ke models mein hain
        import suppliers.models