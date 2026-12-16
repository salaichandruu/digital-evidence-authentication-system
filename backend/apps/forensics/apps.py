import sys
from django.apps import AppConfig


class ForensicsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.forensics"

    def ready(self):
        # Skip heavy TF preload during schema/migration management commands
        mgmt_cmds = {"makemigrations", "migrate", "collectstatic", "shell"}
        if any(cmd in sys.argv for cmd in mgmt_cmds):
            return
        from .cnn_service import preload_cnn_model
        preload_cnn_model()
