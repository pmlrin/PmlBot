import asyncio
import hashlib
import io
import re

import httpx
from nonebot import (
    get_driver,
    on_regex,
)
from nonebot.adapters.onebot.v11 import (
    Bot,
    MessageEvent,
    MessageSegment,
)
from nonebot.log import logger
from nonebot.plugin import PluginMetadata
from nonebot.typing import T_State

from .config import Config
from .make_image import generate_quote_image

# v0.5.0

__plugin_meta__ = PluginMetadata(
    name="群聊语录库",
    description="一款QQ群语录库——支持上传聊天截图为语录，随机投放语录，关键词搜索语录精准投放",
    usage="语录 上传 删除",
    type="application",
    homepage="https://github.com/RongRongJi/nonebot_plugin_quote",
    config=Config,
    supported_adapters={"~onebot.v11"},
    extra={
        "author": "RongRongJi",
        "version": "v0.4.3",
    },
)

plugin_config = Config.parse_obj(get_driver().config.dict())
plugin_config.global_superuser = list(
    {*plugin_config.global_superuser, *plugin_config.superusers}
)

record_dict = {}
inverted_index = {}
forward_index = {}

render_quote = on_regex(
    pattern="^{}生成$".format(re.escape(plugin_config.quote_startcmd))
)


@render_quote.handle()
async def render_quote_handle(bot: Bot, event: MessageEvent, state: T_State):

    global inverted_index
    global record_dict
    global forward_index

    if event.reply:
        size = 640
        qqid = event.reply.sender.user_id
        raw_message = event.reply.message.extract_plain_text().strip()
        card = (
            event.reply.sender.card
            if event.reply.sender.card not in (None, "")
            else event.reply.sender.nickname
        )
        session_id = event.get_session_id()
    else:
        await render_quote.finish()

    if raw_message:
        url = f"http://q1.qlogo.cn/g?b=qq&nk={qqid}&s={size}"

        async def download_url(url: str) -> bytes:
            async with httpx.AsyncClient() as client:
                for i in range(3):
                    try:
                        resp = await client.get(url, timeout=10)
                        resp.raise_for_status()
                        return resp.content
                    except Exception as e:
                        logger.warning(f"Error downloading {url}, retry {i}/3: {e}")
                        await asyncio.sleep(3)
            raise httpx.NetworkError(f"{url} 下载失败！")

        data = await download_url(url)
        if hashlib.md5(data).hexdigest() == "acef72340ac0e914090bd35799f5594e":
            url = f"http://q1.qlogo.cn/g?b=qq&nk={qqid}&s=100"
            data = await download_url(url)

        if data:
            image_file = io.BytesIO(data)
            img_data = generate_quote_image(image_file, raw_message, card)

            msg = MessageSegment.image(img_data)
            response = await bot.call_api(
                "send_group_msg",
                **{"group_id": int(session_id.split("_")[1]), "message": msg},
            )
    else:
        await render_quote.send("空内容")

    await render_quote.finish()
