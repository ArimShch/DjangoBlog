from django.apps import AppConfig


class AccountsConfig(AppConfig):
    name = 'apps.accounts'
    default_auto_field = 'django.db.models.BigAutoField'
    verbose_name = 'Аккаунты'

    def ready(self):
        import apps.accounts.signals


