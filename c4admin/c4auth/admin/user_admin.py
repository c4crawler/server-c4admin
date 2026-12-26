from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.utils.translation import gettext_lazy as _

from c4auth.caches import SecretKeyCache


def _build_fieldsets() -> tuple:
    parent_fieldsets = tuple(DjangoUserAdmin.fieldsets or ())
    return ((None, {"fields": ("username", "password", "secret_key", "uid")}),) + parent_fieldsets[1:]


class UserAdmin(DjangoUserAdmin):
    readonly_fields = ("secret_key", "uid")
    fieldsets = _build_fieldsets()
    ordering = ("-id",)
    actions = ("sync_secret_key_cache",)
    list_display = (
        "id",
        "username",
        "email",
        "first_name",
        "last_name",
        "is_staff",
        "masked_secret_key",
        "uid",
    )

    @admin.display(description=_("密钥"))
    def masked_secret_key(self, obj):
        if not obj.secret_key:
            return ""
        return f"{obj.secret_key[:10]}..."

    @admin.action(description=_("同步 SecretKey 缓存"))
    def sync_secret_key_cache(self, request, queryset):
        # 手动修复缓存与 DB 不一致时使用（如钩子覆盖不到的变更路径）
        SecretKeyCache().sync_by_users(list(queryset), is_delete=False, ignore_user_info=False)
        self.message_user(request, _("已同步 %(count)d 个用户的缓存。") % {"count": queryset.count()})

    def save_related(self, request, form, formsets, change):
        # 注意：权限相关字段（groups/user_permissions）是 m2m，
        # 在 save_related 里的 form.save_m2m() 阶段才落库，
        # 因此同步缓存必须挂在这里而不是 save_model
        super().save_related(request, form, formsets, change)
        SecretKeyCache().sync_by_users([form.instance], is_delete=False, ignore_user_info=False)

    def delete_model(self, request, obj):
        super().delete_model(request, obj)
        SecretKeyCache().sync_by_users([obj], is_delete=True, ignore_user_info=False)

    def delete_queryset(self, request, queryset):
        users = list(queryset)
        super().delete_queryset(request, queryset)
        SecretKeyCache().sync_by_users(users, is_delete=True, ignore_user_info=False)
