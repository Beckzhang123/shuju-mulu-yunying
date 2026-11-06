"""数据库查询工具，通过 HTTP API 调用 db_service 服务间接访问 MySQL。"""

from __future__ import annotations

import os
from typing import Any

import requests


class DBConfigError(ValueError):
    """服务地址配置缺失或无效时抛出。"""


class DBQueryError(RuntimeError):
    """查询执行失败时抛出（HTTP 错误或服务端业务错误）。"""


class DBServiceTool:
    """通过 REST API 查询数据库的客户端工具。

    所有 SQL 查询通过 POST /query 发送到 db_service 服务执行，
    数据库凭据统一由服务端管理，客户端无需直连数据库。
    """

    def __init__(self, env_path: str | None = None) -> None:
        if env_path:
            from dotenv import load_dotenv
            load_dotenv(dotenv_path=env_path)
        self._base_url = self._load_config()

    def _load_config(self) -> str:
        url = os.getenv("DB_SERVICE_URL", "http://10.252.12.66:8000")
        url = url.rstrip("/")
        return url

    # ---- 公开接口 ----

    def test_connection(self) -> bool:
        """调用 /health 端点验证服务及数据库连通性。"""
        try:
            resp = requests.post(f"{self._base_url}/health", timeout=10)
            resp.raise_for_status()
            data = resp.json()
            return data.get("status") == "ok" and data.get("database") is True
        except requests.RequestException as exc:
            raise ConnectionError(
                f"无法连接到数据库服务 ({self._base_url}): {exc}"
            ) from exc

    def query(
        self,
        sql: str,
        params: dict[str, Any] | list[Any] | tuple[Any, ...] | None = None,
    ) -> list[dict[str, Any]]:
        """执行只读 SQL 查询，返回结果列表。

        Args:
            sql:  SELECT / SHOW / DESCRIBE / EXPLAIN 语句。
            params: 可选的参数化查询参数，支持 dict / list / tuple。
        """
        payload: dict[str, Any] = {"sql": sql}
        if params is not None:
            # 将 tuple 转为 list 以便 JSON 序列化
            if isinstance(params, tuple):
                params = list(params)
            payload["params"] = params

        try:
            resp = requests.post(
                f"{self._base_url}/query",
                json=payload,
                timeout=30,
            )
            resp.raise_for_status()
            body = resp.json()
        except requests.RequestException as exc:
            raise DBQueryError(f"请求失败: {exc}") from exc

        if not body.get("success"):
            raise DBQueryError(body.get("message", "未知错误"))

        return body.get("data") or []

    def close(self) -> None:
        """兼容方法，HTTP 客户端无需关闭连接。"""
        return None


if __name__ == "__main__":
    db = DBServiceTool()
    ok = db.test_connection()
    print({"connected": ok, "service_url": db._base_url})
