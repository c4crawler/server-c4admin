from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin as DjangoGroupAdmin
from django.utils.translation import gettext_lazy as _

from c4auth.caches import SecretKeyCache
from c4auth.models import User


class GroupAdmin(DjangoGroupAdmin):
    actions = ("sync_secret_key_cache",)

    @admin.action(description=_("同步 SecretKey 缓存"))
    def sync_secret_key_cache(self, request, queryset):
        # 手动修复缓存与 DB 不一致时使用；组变更不影响 user_info，
        # 用默认的 ignore_user_info=True
        users = list(User.objects.filter(groups__in=queryset).distinct())
        SecretKeyCache().sync_by_users(users)
        self.message_user(
            request,
            _("已同步 %(count)d 个组、共 %(user_count)d 个用户的缓存。")
            % {
                "count": queryset.count(),
                "user_count": len(users),
            },
        )

    def save_related(self, request, form, formsets, change):
        # 同 UserAdmin：组-用户/组-权限的关联在 form.save_m2m() 阶段才落库
        super().save_related(request, form, formsets, change)
        users = list(User.objects.filter(groups=form.instance))
        SecretKeyCache().sync_by_users(users)

    def delete_model(self, request, obj):
        users = list(User.objects.filter(groups=obj))
        super().delete_model(request, obj)
        SecretKeyCache().sync_by_users(users)

    def delete_queryset(self, request, queryset):
        groups = list(queryset)
        users = list(User.objects.filter(groups__in=groups).distinct())
        super().delete_queryset(request, queryset)
        SecretKeyCache().sync_by_users(users)
