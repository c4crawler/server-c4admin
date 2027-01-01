from typing import ClassVar

from c4conf.apps import C4ConfConfig


class DBRouter:
    independent_app_labels: ClassVar[set] = {
        C4ConfConfig.name,
    }

    def db_for_read(self, model, **hints):
        app_label = model._meta.app_label
        if app_label in self.independent_app_labels:
            return app_label
        return None

    def db_for_write(self, model, **hints):
        app_label = model._meta.app_label
        if app_label in self.independent_app_labels:
            return app_label
        return None

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        if app_label in self.independent_app_labels:
            return db == app_label
        else:
            return db == "default"
