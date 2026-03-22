from nonebot import get_plugin_config
from nonebot.plugin import PluginMetadata
import nonebot
from .config import Config
from nonebot.adapters.onebot.v11 import (
    GroupMessageEvent,
    MessageEvent,
    MessageSegment,
    Bot,
)
from nonebot.adapters.onebot.v12 import Bot
from nonebot.adapters import Bot, Event, Message

__plugin_meta__ = PluginMetadata(
    name="helper",
    description="",
    usage="",
    config=Config,
)

config = get_plugin_config(Config)

help = nonebot.on_command("help", aliases={"帮助"}, block=True)


@help.handle()
async def handle_help(bot: Bot, groupevent: GroupMessageEvent):
    curGroup = str(groupevent.group_id)
    msg_list = []
    msg_list.append(
        {
            "type": "node",
            "data": {
                "name": "帮助1",
                "uin": 0,
                "content": "/帮选 /选择 /挑一个 /帮我选\n参数：任意个 [str]\n—— 从字符串中随机一个选择发送",
            },
        }
    )
    msg_list.append(
        {
            "type": "node",
            "data": {
                "name": "帮助2",
                "uin": 0,
                "content": "发送 “/表情包制作” 查看表情列表\n发送 “/表情详情 + 关键词” 查看表情详细信息和表情预览\n发送 “/表情搜索 + 关键词” 查找相关的表情",
            },
        }
    )
    msg_list.append(
        {
            "type": "node",
            "data": {
                "name": "帮助3",
                "uin": 0,
                "content": "/今日小猪 —— 抽取今日小猪\n/随机小猪 [int](1-20) —— 获取指定数量猪猪图\n/找猪 [str] —— 按照关键词寻找小猪",
            },
        }
    )
    msg_list.append(
        {
            "type": "node",
            "data": {
                "name": "帮助4",
                "uin": 0,
                "content": "[emoji]+[emoji] —— emoji 合成",
            },
        }
    )
    msg_list.append(
        {
            "type": "node",
            "data": {
                "name": "帮助5",
                "uin": 0,
                "content": "vv [str]：搜索相关的维维语录\nvv [回复某人消息]：搜索被回复消息相关的维维语录",
            },
        }
    )
    msg_list.append(
        {
            "type": "node",
            "data": {
                "name": "帮助6",
                "uin": 0,
                "content": "/语录 /黑历史 /野史 —— 随机回复语录\n[@at] —— 回复某人语录\n合订本 [@at] —— 回复全部语录\n删除 [int] —— 删除某编号语录",
            },
        }
    )
    msg_list.append(
        {
            "type": "node",
            "data": {
                "name": "帮助7",
                "uin": 0,
                "content": "[回复消息] 生成 —— 为回复消息生成语录式图片",
            },
        }
    )
    msg_list.append(
        {
            "type": "node",
            "data": {
                "name": "帮助8",
                "uin": 0,
                "content": "wordle.help —— wordle 游戏的帮助",
            },
        }
    )
    msg_list.append(
        {
            "type": "node",
            "data": {
                "name": "帮助9",
                "uin": 0,
                "content": "/色图 /涩图 —— 发送随机图片",
            },
        }
    )
    msg_list.append(
        {
            "type": "node",
            "data": {
                "name": "帮助10",
                "uin": 0,
                "content": "/运行 /code /run [str(语言)] [str(代码)] —— 运行代码\n目前支持的语言有:\nkotlin/java/lua/nodejs/go/swift/rust/ruby/c#/c++/c/python/php/bash/groovy/asm/R/vb/typescript/pascal\n编译错误等不会回复",
            },
        }
    )
    msg_list.append(
        {
            "type": "node",
            "data": {
                "name": "帮助11",
                "uin": 0,
                "content": "p 帮助 —— 柚子瓣相关帮助",
            },
        }
    )
    msg_list.append(
        {
            "type": "node",
            "data": {
                "name": "帮助12",
                "uin": 0,
                "content": "/calc —— 开始随机计算器游戏\n/calc [int] —— 指定关卡\n/calc 帮助 —— 查看帮助",
            },
        }
    )
    await bot.send_group_forward_msg(group_id=curGroup, messages=msg_list)
