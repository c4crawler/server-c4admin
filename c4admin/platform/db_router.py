# -*- coding: utf-8 -*-
from c4auth.apps import C4AuthConfig
from c4conf.apps import C4ConfConfig


class DBRouter:
    app_label2db = {
        C4AuthConfig.name: "default",
        C4ConfConfig.name: C4ConfConfig.name,
    }

    def db_for_read(self, model, **hints):
        return self.app_label2db.get(model._meta.app_label)

    def db_for_write(self, model, **hints):
        return self.app_label2db.get(model._meta.app_label)

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        target_db = self.app_label2db.get(app_label)
        if target_db:
            return db == target_db
        return None
