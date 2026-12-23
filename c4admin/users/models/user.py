import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    uid = models.UUIDField(verbose_name=_("uid"), unique=True, default=uuid.uuid4)

    class Meta(AbstractUser.Meta):
        db_table = "user"
