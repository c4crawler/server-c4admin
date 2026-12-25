import secrets
import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


def _generate_secret_key() -> str:
    return f"sk-{secrets.token_urlsafe(48)}"


class User(AbstractUser):
    uid = models.UUIDField(verbose_name=_("uid"), unique=True, default=uuid)
    secret_key = models.CharField(verbose_name=_("密钥"), max_length=128, unique=True, default=_generate_secret_key)

    class Meta(AbstractUser.Meta):
        db_table = "user"
