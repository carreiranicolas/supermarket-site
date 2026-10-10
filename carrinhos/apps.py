from django.apps import AppConfig


class CarrinhosConfig(AppConfig):
    name = 'carrinhos'

    def ready(self):
        from . import signals
