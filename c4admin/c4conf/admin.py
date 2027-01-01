from collections.abc import Mapping
from typing import Any, ClassVar

from django.contrib import admin
from django.db.models import Field, JSONField
from django.utils.translation import gettext_lazy as _
from jsoneditor.forms import JSONEditor  # type: ignore[import-untyped]


class ConfAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "main_key",
        "member_count",
        "created_time",
        "updated_time",
    )
    search_fields = ("main_key",)
    ordering = ("-id",)
    list_per_page = 20

    @admin.display(description=_("成员个数"))
    def member_count(self, obj):
        return len(obj.conf)

    formfield_overrides: ClassVar[Mapping[type[Field[Any, Any]], Mapping[str, Any]]] = {
        JSONField: {
            "widget": JSONEditor(
                init_options={"mode": "code", "modes": ["tree", "code", "view"]},
                ace_options={"readOnly": False},
            )
        }
    }
