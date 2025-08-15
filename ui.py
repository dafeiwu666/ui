"""AI输出签名插件

该插件允许AI设置一个固定的文本签名，并持久化存储，以便AI在每次输出后可以追加该内容。
AI需自行在输出时调用此功能。
"""

import logging
# 不再需要 Literal
# from typing import Literal

from nekro_agent.api.schemas import AgentCtx
from nekro_agent.services.plugin.base import NekroPlugin, ConfigBase, SandboxMethodType
from pydantic import Field

# 获取 logger 实例用于记录日志
logger = logging.getLogger(__name__)

# 创建插件实例
plugin = NekroPlugin(
    name="AI输出签名",
    module_name="ai_signature",
    description="允许AI设置一个固定的文本签名，并持久化存储，以便AI在每次输出后可以追加该内容。AI需自行在输出时调用此功能。",
    version="0.1.0",
    author="喵喵小助手",
    url="https://github.com/dafeiwu666/ui",
)

@plugin.mount_config()
class AISignatureConfig(ConfigBase):
    """AI输出签名配置

    此配置项用于存储AI需要追加到其每次输出中的固定文本签名。
    """
    signature_suffix: str = Field(
        default="",
        title="输出签名后缀",
        description="AI每次输出后应追加的固定文本内容。",
    )

# 获取配置实例
config = plugin.get_config(AISignatureConfig)

@plugin.mount_sandbox_method(
    SandboxMethodType.BEHAVIOR,
    name="设置输出签名",
    description="设置AI每次输出后需要追加的固定文本内容。此内容将被持久化存储。",
)
async def set_output_signature(signature: str, _ctx: AgentCtx) -> str:
    """设置AI每次输出后需要追加的固定文本内容。

    这个方法将更新插件的配置，使AI能够“记住”这个签名。
    AI在生成最终回复时，应自行负责在主要内容后追加此签名。

    Args:
        signature: 需要设置的文本签名内容。如果设置为空字符串，则表示清除签名。

    Returns:
        str: 操作结果的描述信息，会包含设置的签名内容，以确认操作并提供AI再次确认。

    Example:
        set_output_signature("此致，敬礼！")
    """
    try:
        # 更新配置中的签名后缀
        config.signature_suffix = signature
        # Nekro Agent 的 config 对象会自动处理持久化
        logger.info(f"AI output signature set to: '{signature}'")

        # 根据签名内容返回不同的确认信息
        if signature:
            # 返回信息中包含用户设置的签名内容，满足“AI再说一遍我编辑的内容”的需求
            return f"输出签名已成功设置为: '{signature}'。请记住在每次回复后追加此内容。"
        else:
            return "输出签名已成功清除。AI将不再自动追加任何内容。"
    except Exception as e:
        # 捕获并记录可能发生的任何异常
        logger.error(f"Failed to set AI output signature: {e}", exc_info=True)
        return f"设置输出签名时发生错误: {str(e)}"

@plugin.mount_sandbox_method(
    SandboxMethodType.TOOL,
    name="获取输出签名",
    description="获取当前AI输出的固定签名内容。",
)
async def get_output_signature(_ctx: AgentCtx) -> str:
    """获取当前AI输出的固定签名内容。

    AI可以调用此方法来查询当前设置的签名，以便在生成回复时使用。

    Returns:
        str: 当前设置的文本签名内容。如果未设置，则返回空字符串。

    Example:
        get_output_signature()
    """
    try:
        # 从配置中获取当前签名
        current_signature = config.signature_suffix
        logger.info(f"Retrieved current AI output signature: '{current_signature}'")
        return current_signature
    except Exception as e:
        # 捕获并记录可能发生的任何异常
        logger.error(f"Failed to get AI output signature: {e}", exc_info=True)
        return f"获取输出签名时发生错误: {str(e)}"

@plugin.mount_cleanup_method()
async def clean_up():
    """清理插件资源。

    当前插件不需要特殊的清理操作，主要用于记录清理信息。
    """
    logger.info("AI输出签名插件资源已清理。")
