import asyncio
import unittest

import httpx

from botoy._internal.action import Action


class TestActionHttpxParams(unittest.TestCase):
    def test_base_request_preserves_query_params_with_httpx_028(self):
        captured_urls = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured_urls.append(request.url)
            return httpx.Response(
                200,
                json={
                    "CgiBaseResponse": {"Ret": 0, "ErrMsg": ""},
                    "ResponseData": {"ok": True},
                },
            )

        async def run():
            action = Action(qq=123456, url="http://127.0.0.1:8086", timeout=20)
            await action.c.aclose()
            action.c = httpx.AsyncClient(
                headers={"Content-Type": "application/json"},
                timeout=25,
                base_url=action.base_url,
                params={"timeout": 20},
                transport=httpx.MockTransport(handler),
            )
            try:
                return await action.baseRequest(
                    "POST",
                    "MagicCgiCmd",
                    "/v1/LuaApiCaller",
                    payload={"CgiCmd": "MessageSvc.PbSendMsg"},
                    params={"extra": "1"},
                )
            finally:
                await action.c.aclose()

        data = asyncio.run(run())
        self.assertEqual(data, {"ok": True})
        self.assertEqual(len(captured_urls), 1)
        params = dict(captured_urls[0].params)
        self.assertEqual(params.get("funcname"), "MagicCgiCmd")
        self.assertEqual(params.get("qq"), "123456")
        self.assertEqual(params.get("extra"), "1")
        self.assertEqual(params.get("timeout"), "20")


if __name__ == "__main__":
    unittest.main()
