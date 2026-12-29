import asyncpg
import pytest

from chatgpt_proxy.db import pool_acquire, pool_acquire_many
from chatgpt_proxy.tests import setup

setup.common_test_setup()


@pytest.mark.asyncio
async def test_pool_acquire_releases_proxy() -> None:
    async with asyncpg.create_pool(setup.db_base_url, min_size=1, max_size=1) as pool:
        async with pool_acquire(pool) as conn:
            pid = conn.get_server_pid()

        async with pool_acquire(pool) as next_conn:
            assert next_conn.get_server_pid() == pid
            with pytest.raises(asyncpg.InterfaceError):
                conn.get_server_pid()


@pytest.mark.asyncio
async def test_pool_acquire_many_reuses_connections() -> None:
    async with asyncpg.create_pool(setup.db_base_url, min_size=2, max_size=2) as pool:
        async with pool_acquire_many(pool, 2) as conns:
            pids = {conn.get_server_pid() for conn in conns}
            assert len(pids) == 2

        assert pool.get_idle_size() == 2
        async with pool_acquire_many(pool, 2) as next_conns:
            assert {conn.get_server_pid() for conn in next_conns} == pids


@pytest.mark.asyncio
async def test_pool_acquire_many_releases_partial_batch() -> None:
    async with asyncpg.create_pool(setup.db_base_url, min_size=2, max_size=2) as pool:
        async with pool_acquire(pool):
            with pytest.raises(TimeoutError):
                async with pool_acquire_many(pool, 2, timeout=1):
                    pytest.fail("Only one connection was available")

            assert pool.get_idle_size() == 1
        assert pool.get_idle_size() == 2
