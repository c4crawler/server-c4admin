import logging
from collections.abc import Iterable
from redis.client import Pipeline
from redis.cluster import ClusterPipeline
from a3redis.bases import RedisClientFactory
from django.contrib.auth.models import Group

from c4auth.models import User

logger = logging.getLogger(__name__)


class SecretKeyCache:
    _mk_sk2perms_prefix = "c4auth:sk2perms"
    _mk_sk2user_info = "c4auth:sk2user-info"

    def _sync_sk2user_info(self, users: Iterable[User], is_delete: bool, pipe: Pipeline | ClusterPipeline):
        count = len(list(users))
        if count == 0:
            logger.info("Zero sk2user_info.")
            return

        for user in users:
            sk = user.secret_key
            if is_delete:
                pipe.delete(sk)
            else:
                is_active = '1' if user.is_active else '0'
                pk = str(user.pk)
                pipe.hset(f'pk:{sk}', pk)
                pipe.hset(f'is_active:{sk}', is_active)

        logger.info(f"Batch {'delete' if is_delete else 'sync'} {count} sk2user_info to cache.")

    def _sync_sk2perms(self, users: Iterable[User], is_delete: bool, pipe: Pipeline | ClusterPipeline):
        count = len(list(users))
        if count == 0:
            logger.info("Zero sk2perms.")
            return

        for user in users:
            sk = user.secret_key
            main_key = f"{self._mk_sk2perms_prefix}:{sk}"
            pipe.delete(main_key)
            if not is_delete:
                if not user.is_active:
                    continue
                perms = user.get_all_permissions()
                if len(perms) == 0:
                    continue
                pipe.sadd(main_key, *perms)
            
        logger.info(f"Batch sync {count} sk2perms to cache.")

    def sync_on_users_create_or_update(self, users: Iterable[User]):
        pipe = RedisClientFactory.get_rdb().pipeline()
        self._sync_sk2user_info(users=users, is_delete=False, pipe=pipe)
        self._sync_sk2perms(users=users, is_delete=False, pipe=pipe)
        pipe.execute()

    def sync_on_users_delete(self, users: Iterable[User]):
        pipe = RedisClientFactory.get_rdb().pipeline()
        self._sync_sk2user_info(users=users, is_delete=True, pipe=pipe)
        self._sync_sk2perms(users=users, is_delete=True, pipe=pipe)
        pipe.execute()
        
    def sync_on_group_create_or_update(self, group: Group):
        users = User.objects.filter(groups=group)
        pipe = RedisClientFactory.get_rdb().pipeline()
        self._sync_sk2perms(users=users, is_delete=False, pipe=pipe)
        pipe.execute()

    def sync_on_group_delete(self, group: Group):
        users = User.objects.filter(groups=group)
        pipe = RedisClientFactory.get_rdb().pipeline()
        self._sync_sk2perms(users=users, is_delete=True, pipe=pipe)
        pipe.execute()
