from nonebot import get_plugin_config
from nonebot.plugin import PluginMetadata
import nonebot
from .config import Config
from nonebot.rule import to_me
import random
import httpx
import json
from nonebot import require
from io import BytesIO

require("nonebot_plugin_alconna")
require("nonebot_plugin_orm")
from nonebot.adapters.onebot.v11 import (
    GroupMessageEvent,
    MessageEvent,
    MessageSegment,
    Bot,
)
from nonebot.adapters.onebot.v12 import Bot
from nonebot.adapters import Bot, Event, Message
from nonebot import logger
from nonebot_plugin_alconna import (
    on_alconna,
    AlconnaMatch,
    Query,
    Match,
    UniMessage,
    At,
    AlcResult,
    AlconnaMatches,
)
from arclet.alconna import Alconna, Args, Option, Arparma, Subcommand
from nonebot_plugin_alconna.uniseg import UniMessage, At, Image
import base64
import time
from dotenv import load_dotenv
import os
from nonebot.params import CommandArg
from nonebot_plugin_orm import Model, async_scoped_session
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import select
from .config import Config

__plugin_meta__ = PluginMetadata(
    name="tools",
    description="",
    usage="",
    config=Config,
)

config = get_plugin_config(Config)


class HisMsg(Model):
    msgId: Mapped[str] = mapped_column(primary_key=True)
    userName: Mapped[str]
    userMsg: Mapped[str]
    msgGroup: Mapped[str]
    userId: Mapped[str]
    ifDel: Mapped[str]


async def get_image_data():
    url = "https://api.yppp.net/pc.php?return=json"
    async with httpx.AsyncClient() as client:
        resp = await client.get(url)
        get_dic = json.loads(resp.text)
    data = get_dic["acgurl"]
    return data


setu = nonebot.on_command("色图", block=True, aliases={"涩图"})


@setu.handle()
async def handle_setu(bot: Bot, event: Event):
    msg = await get_image_data()
    msg_list = []
    msg_list.append(
        {
            "type": "node",
            "data": {
                "name": "你们要看的涩图",
                "uin": event.self_id,
                "content": MessageSegment.image(msg),
            },
        }
    )
    await bot.send_group_forward_msg(group_id=event.group_id, messages=msg_list)


choice = nonebot.on_command("帮选", aliases={"选择", "挑一个", "帮我选"}, block=True)


@choice.handle()
async def handle_choice(args: Message = CommandArg()):
    clist = args.extract_plain_text().split()
    clen = len(clist)
    ch = random.randint(0, clen - 1)
    await choice.finish(f"命运为你挑选：{clist[ch]}")


hisMsg = on_alconna(
    Alconna(
        ["/语录", "/黑历史", "/野史"],
        Args["at;?", At],
        Option(
            "删除",
            Args["del", int],
        ),
        Option(
            "合订本",
            Args["at;?", At],
        ),
    )
)


@hisMsg.handle()
async def handle_hismsg(
    msgevent: MessageEvent,
    event: Event,
    bot: Bot,
    session: async_scoped_session,
    groupevent: GroupMessageEvent,
    result: Arparma = AlconnaMatches(),
):
    opt = ""
    curGroup = str(groupevent.group_id)
    curId = str(event.get_user_id())
    queryGroup = (await session.execute(select(HisMsg).order_by(HisMsg.msgId))).all()
    length = len(queryGroup)

    if msgevent.reply:
        msg_id = str(msgevent.reply.message_id)
        msg = await bot.get_msg(message_id=msg_id)

        for i in queryGroup:
            if i.HisMsg.msgId == msg_id:
                i.HisMsg.ifDel = ""
                await session.commit()
                await hisMsg.finish("语录已记录")

        data = HisMsg()
        data.msgId = msg_id
        data.userName = (
            str(msg["sender"]["card"]) + "（" + str(msg["sender"]["nickname"]) + "）"
        )
        if str(msg["sender"]["card"]) == "":
            data.userName = str(msg["sender"]["nickname"])
        data.userId = str(msg["sender"]["user_id"])
        data.userMsg = str(msg["raw_message"])
        data.msgGroup = curGroup
        data.ifDel = ""
        session.add(data)
        logger.info(msg)
        await session.commit()
        await hisMsg.finish("语录已记录")

    elif result.find("删除"):
        delId = str(result.query[int]("删除.del"))
        for i in queryGroup:
            if i.HisMsg.msgId == delId:
                if i.HisMsg.userId == curId:
                    await hisMsg.finish("不能删除自己的语录！")
                else:
                    i.HisMsg.ifDel = "deleted"
                    await session.commit()
                    await hisMsg.finish("已删除")
        await hisMsg.finish("未找到语录")

    elif result.find("合订本"):
        at = 0
        if result.find("合订本.at"):
            at = str(result.query[At]("合订本.at").target)
        msg_list = []
        flag = 0

        for i in queryGroup:
            if (
                (i.HisMsg.userId == at or at == 0)
                and i.HisMsg.msgGroup == curGroup
                and i.HisMsg.ifDel != "deleted"
            ):
                msg_list.append(
                    {
                        "type": "node",
                        "data": {
                            "name": "你们要看的合订本",
                            "uin": i.HisMsg.userId,
                            "content": i.HisMsg.userMsg
                            + "\n↑ 语录编号："
                            + i.HisMsg.msgId
                            + "\n↑ 发送者："
                            + i.HisMsg.userName,
                        },
                    }
                )
                flag = 1

        if flag == 1:
            await bot.send_group_forward_msg(group_id=curGroup, messages=msg_list)
        else:
            await hisMsg.finish("无语录")

    else:
        if length == 0:
            await hisMsg.finish("无语录")

        ret = queryGroup[random.randint(0, length - 1)]
        count = 0
        if result.find("at"):
            opt = str(result.query[At]("at").target)
        while (
            ret.HisMsg.msgGroup != curGroup
            or (opt != "" and opt != ret.HisMsg.userId)
            or ret.HisMsg.ifDel == "deleted"
        ):
            ret = queryGroup[random.randint(0, length - 1)]
            count += 1
            if count >= 50000:
                await hisMsg.finish("无语录")

        msg = (
            ret.HisMsg.userMsg
            + "\n↑ 语录编号："
            + ret.HisMsg.msgId
            + "\n↑ 发送者："
            + ret.HisMsg.userName
        )
        await bot.send_group_msg(group_id=curGroup, message=msg)
