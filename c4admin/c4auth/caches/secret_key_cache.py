import logging

from a3redis.bases import RedisClientFactory
from redis.client import Pipeline
from redis.cluster import ClusterPipeline

from c4auth.models import User

logger = logging.getLogger(__name__)


class SecretKeyCache:
    _mk_sk2perms_prefix = "c4auth:sk2perms"
    _mk_sk2user_info = "c4auth:sk2user-info"

    def _sync_sk2user_info(self, users: list[User], is_delete: bool, pipe: Pipeline | ClusterPipeline):
        # 为了省main_key个数，所以用hkey去做保存，pk与is_active用于普通服务排查用户是否有效
        for user in users:
            sk = user.secret_key
            if is_delete:
                pipe.hdel(self._mk_sk2user_info, f"is_active:{sk}")
                pipe.hdel(self._mk_sk2user_info, f"pk:{sk}")
            else:
                pipe.hset(self._mk_sk2user_info, f"pk:{sk}", str(user.pk))
                pipe.hset(self._mk_sk2user_info, f"is_active:{sk}", "1" if user.is_active else "0")

        logger.info(f"Batch {'delete' if is_delete else 'sync'} {len(users)} sk2user_info to cache.")

    def _sync_sk2perms(self, users: list[User], is_delete: bool, pipe: Pipeline | ClusterPipeline):
        valid_count = 0
        for user in users:
            main_key = f"{self._mk_sk2perms_prefix}:{user.secret_key}"
            pipe.delete(main_key)
            if not is_delete and user.is_active:
                perms = user.get_all_permissions()
                if len(perms) > 0:
                    pipe.sadd(main_key, *perms)
                    valid_count += 1

        logger.info(f"Batch {'delete' if is_delete else 'sync'} [{valid_count}/{len(users)}] sk2perms to cache.")

    def sync_by_users(self, users: list[User], is_delete: bool = False, ignore_user_info: bool = True):
        # is_delete表示要清空用户信息，只有在用户相关操作时才会使用
        # group等相关更新时，不会影响到user_info，可以ignore
        if len(users) == 0:
            logger.info("Zero users to sync.")
            return

        pipe = RedisClientFactory.get_rdb().pipeline()
        if not ignore_user_info:
            self._sync_sk2user_info(users=users, is_delete=is_delete, pipe=pipe)
        self._sync_sk2perms(users=users, is_delete=is_delete, pipe=pipe)
        pipe.execute()
