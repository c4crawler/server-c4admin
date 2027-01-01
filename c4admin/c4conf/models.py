from django.db import models
from django.utils.translation import gettext_lazy as _


class Conf(models.Model):
    main_key = models.CharField(verbose_name=_("主键"), max_length=64, unique=True)
    conf = models.JSONField(verbose_name=_("配置"), default=dict)
    created_time = models.DateTimeField(_("创建时间"), db_index=True, auto_now_add=True)
    updated_time = models.DateTimeField(_("更新时间"), db_index=True, auto_now=True)

    class Meta:
        verbose_name = _("配置")
        verbose_name_plural = _("配置")

    def __str__(self) -> str:
        return self.main_key
