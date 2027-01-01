from typing import ClassVar

from dj3admin.sites.ordered_admin_site import OrderedAdminSite
from dj3admin.sites.throttled_login_form import ThrottledLoginForm
from django.contrib.auth.apps import AuthConfig
from django.contrib.auth.models import Group
from django.utils.translation import gettext_lazy

from c4auth.admin import GroupAdmin, UserAdmin
from c4auth.apps import C4AuthConfig
from c4auth.models import User
from c4conf.admin import ConfAdmin
from c4conf.apps import C4ConfConfig
from c4conf.models import Conf


class C4AdminSite(OrderedAdminSite):
    login_form = ThrottledLoginForm

    site_title = gettext_lazy("C4管理")
    site_header = gettext_lazy("C4后台")

    ordered_apps: ClassVar[dict] = {
        C4ConfConfig: {
            "index": 4,
            "models": {
                Conf: {"index": 1},
            },
        },
        C4AuthConfig: {
            "index": 9,
            "models": {
                User: {"index": 1},
            },
        },
        AuthConfig: {
            "index": 10,
            "models": {
                Group: {"index": 1},
            },
        },
    }


c4admin_site = C4AdminSite(name="c4admin")

c4admin_site.register(Conf, ConfAdmin)
c4admin_site.register(User, UserAdmin)
c4admin_site.register(Group, GroupAdmin)
