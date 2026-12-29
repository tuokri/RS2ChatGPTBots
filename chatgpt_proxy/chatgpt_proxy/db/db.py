# MIT License
#
# Copyright (c) 2025 Tuomo Kriikkula
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

"""Database connection interface and pool helpers."""

from collections.abc import AsyncIterator
from contextlib import AbstractAsyncContextManager, AsyncExitStack, asynccontextmanager
from typing import Any, Protocol

from asyncpg import Pool, Record

_default_acquire_timeout = 5.0


class Connection(Protocol):
    """Operations shared by direct and pooled connections, excluding ownership."""

    async def execute(
            self, query: str, *args: object, timeout: float | None = None,
    ) -> str: ...

    async def fetch(
            self, query: str, *args: object, timeout: float | None = None,
    ) -> list[Record]: ...

    async def fetchrow(
            self, query: str, *args: object, timeout: float | None = None,
    ) -> Record | None: ...

    async def fetchval(
            self, query: str, *args: object, timeout: float | None = None,
    ) -> Any: ...

    def transaction(self) -> AbstractAsyncContextManager[None]: ...

    def get_server_pid(self) -> int: ...


@asynccontextmanager
async def pool_acquire(
        pool: Pool,
        timeout: float = _default_acquire_timeout,
) -> AsyncIterator[Connection]:
    async with pool.acquire(timeout=timeout) as conn:
        yield conn


@asynccontextmanager
async def pool_acquire_many(
        pool: Pool,
        count: int,
        timeout: float = _default_acquire_timeout,
) -> AsyncIterator[list[Connection]]:
    async with AsyncExitStack() as stack:
        conns = [
            await stack.enter_async_context(pool_acquire(pool, timeout))
            for _ in range(count)
        ]
        yield conns
