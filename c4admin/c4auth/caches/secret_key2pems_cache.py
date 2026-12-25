import logging
from collections.abc import Iterable

from a3redis.bases import RedisClientFactory
from django.contrib.auth.models import Group

from c4auth.models import User

logger = logging.getLogger(__name__)


class SecretKey2PermsCache:
    _main_key_prefix = "c4auth:sk2perms:"

    def _save(self, sk2perms: dict[str, set[str]]):
        if len(sk2perms) == 0:
            return

        pipe = RedisClientFactory.get_rdb().pipeline()
        for sk, perms in sk2perms.items():
            main_key = f"{self._main_key_prefix}:{sk}"
            pipe.sadd(main_key, *perms)
        pipe.execute()

        logger.info(f"Batch save {len(sk2perms)} sk2perms to cache.")

    def save_by_users(self, users: Iterable[User]):
        sk2perms: dict[str, set[str]] = {}

        for user in users:
            if not user.is_active:
                continue

            perms = user.get_all_permissions()
            if len(perms) == 0:
                logger.info(f"User `{user.username}` has no perms.")
                continue

            sk2perms[user.secret_key]

        self._save(sk2perms)

    def save_by_group(self, group: Group):
        users = group.user_set.all()
        self.save_by_users(users)
