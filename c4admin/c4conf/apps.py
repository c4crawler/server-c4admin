from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class C4ConfConfig(AppConfig):
    name = 'c4conf'
    verbose_name = _("配置")
