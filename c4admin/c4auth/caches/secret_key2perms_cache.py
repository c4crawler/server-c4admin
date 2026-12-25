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
            logger.info("Zero sk2perms.")
            return

        pipe = RedisClientFactory.get_rdb().pipeline()
        for sk, perms in sk2perms.items():
            main_key = f"{self._main_key_prefix}:{sk}"
            pipe.delete(main_key)
            if len(perms) > 0:
                pipe.sadd(main_key, *perms)
        pipe.execute()

        logger.info(f"Batch save {len(sk2perms)} sk2perms to cache.")

    def sync_by_users(self, users: Iterable[User]):
        sk2perms: dict[str, set[str]] = {}

        for user in users:
            if not user.is_active:
                perms = set()
            else:
                perms = user.get_all_permissions()
            sk2perms[user.secret_key] = perms

        self._save(sk2perms)

    def sync_by_group(self, group: Group):
        users = User.objects.filter(groups=group)
        self.sync_by_users(users)

    def delete_by_users(self, users: Iterable[User]):
        sks = [u.secret_key for u in users if u.secret_key]
        if len(sks) == 0:
            logger.info("Zero sk2perms to delete.")
            return

        pipe = RedisClientFactory.get_rdb().pipeline()
        for sk in sks:
            pipe.delete(f"{self._main_key_prefix}:{sk}")
        pipe.execute()

        logger.info(f"Batch delete {len(sks)} sk2perms from cache.")
