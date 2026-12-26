from a3redis.bases import RedisClientFactory
from django.apps import AppConfig
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class C4AuthConfig(AppConfig):
    name = "c4auth"
    verbose_name = _("鉴权")

    def ready(self):
        RedisClientFactory.init_redis_clients(conf=settings.REDIS)
