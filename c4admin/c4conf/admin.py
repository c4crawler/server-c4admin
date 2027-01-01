from django.contrib import admin
from django.db.models import JSONField
from jsoneditor.forms import JSONEditor


class ConfAdmin(admin.ModelAdmin):
    list_display = ('id', 'main_key', 'created_time', 'updated_time',)
    search_fields = ("main_key", )
    ordering = ("-id",)
    list_per_page = 20

    formfield_overrides = {
        JSONField: {
            "widget": JSONEditor(
                init_options={"mode": "tree", "modes": ['tree', 'code', 'view']},
                ace_options={"readOnly": False},
            )
        }
    }
