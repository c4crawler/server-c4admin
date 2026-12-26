from django.contrib.auth.admin import GroupAdmin as DjangoGroupAdmin

from c4auth.caches import SecretKeyCache
from c4auth.models import User


class GroupAdmin(DjangoGroupAdmin):
    def save_related(self, request, form, formsets, change):
        # 同 UserAdmin：组-用户/组-权限的关联在 form.save_m2m() 阶段才落库
        super().save_related(request, form, formsets, change)
        users = list(User.objects.filter(groups=form.instance))
        SecretKeyCache().sync_by_users(users, is_delete=False)

    def delete_model(self, request, obj):
        # 删除组后其成员权限会变化，需先取出成员再删，
        # 删除完成后重新计算这些用户的权限（而非整段清空，
        # 他们可能还从其它组/直接权限获得授权）
        users = list(User.objects.filter(groups=obj))
        super().delete_model(request, obj)
        SecretKeyCache().sync_by_users(users, is_delete=True)

    def delete_queryset(self, request, queryset):
        groups = list(queryset)
        users = list(User.objects.filter(groups__in=groups).distinct())
        super().delete_queryset(request, queryset)
        SecretKeyCache().sync_by_users(users, is_delete=True)
