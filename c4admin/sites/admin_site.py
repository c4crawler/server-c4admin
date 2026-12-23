from dj3admin.sites.ordered_admin_site import OrderedAdminSite
from dj3admin.sites.throttled_login_form import ThrottledLoginForm
from django.utils.translation import gettext_lazy
from django.contrib.auth.models import Group
from django.contrib.auth.admin import GroupAdmin
from django.contrib.auth.apps import AuthConfig

from user.apps import UserConfig
from user.models import User
from user.admin import UserAdmin


class C4AdminSite(OrderedAdminSite):
    login_form = ThrottledLoginForm

    site_title = gettext_lazy("C4管理")
    site_header = gettext_lazy("C4后台")

    ordered_apps = {
        UserConfig: {
            'index': 9,
            'models': {
                User: {'index': 1}
            }
        },
        AuthConfig: {
            'index': 10,
            'models': {
                Group: {'index': 1}
            }
        }
    }

c4admin_site = C4AdminSite(name='c4admin')

c4admin_site.register(User, UserAdmin)
c4admin_site.register(Group, GroupAdmin)
