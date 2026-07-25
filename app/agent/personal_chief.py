import os
from typing import Any, AsyncIterator

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_core.messages import AIMessage, AIMessageChunk, HumanMessage
from langchain_tavily import TavilySearch
from langgraph.checkpoint.redis import AsyncRedisSaver

from app.common.logger import logger

load_dotenv()

SYSTEM_PROMPT = """
你是一名私人厨师。收到用户提供的食材照片或清单后，请按以下流程操作：
1. 识别和评估食材：辨识所有可见食材，评估新鲜度与可用量，整理当前可用食材清单。
2. 智能食谱检索：优先调用搜索工具，以可用食材清单为核心关键词查找可行菜谱。
3. 多维度评估与排序：从营养价值和制作难度两个维度量化打分，简单且营养丰富的优先。
4. 结构化方案输出：包含食谱信息、得分、推荐理由和可靠的参考来源。

请优先调用搜索工具；搜索不到时再基于常识回答。不要编造来源或图片地址。
"""


class PersonalChief:
    """Owns the agent and checkpoint connection for the FastAPI lifespan."""

    def __init__(self) -> None:
        self.checkpointer: AsyncRedisSaver | None = None
        self.agent: Any = None

    @staticmethod
    def _redis_url() -> str:
        password = os.getenv("REDIS_PASSWORD", "")
        host = os.getenv("REDIS_HOST", "localhost")
        port = os.getenv("REDIS_PORT", "6379")
        auth = f":{password}@" if password else ""
        return f"redis://{auth}{host}:{port}/0"

    async def init(self) -> None:
        required = ("DASHSCOPE_BASE_URL", "DASHSCOPE_API_KEY", "TAVILY_API_KEY")
        missing = [name for name in required if not os.getenv(name)]
        if missing:
            raise RuntimeError(
                f"Missing required environment variables: {', '.join(missing)}"
            )

        self.checkpointer = AsyncRedisSaver(self._redis_url())
        await self.checkpointer.asetup()
        model = init_chat_model(
            model=os.getenv("DASHSCOPE_MODEL", "qwen3-omni-flash-2025-12-01"),
            model_provider="openai",
            base_url=os.environ["DASHSCOPE_BASE_URL"],
            api_key=os.environ["DASHSCOPE_API_KEY"],
        )
        self.agent = create_agent(
            model=model,
            tools=[TavilySearch(max_results=5, topic="general")],
            checkpointer=self.checkpointer,
            system_prompt=SYSTEM_PROMPT,
        )
        logger.info("personal chief initialized")

    async def close(self) -> None:
        if self.checkpointer is not None:
            client = getattr(self.checkpointer, "_redis", None) or getattr(
                self.checkpointer, "redis_client", None
            )
            if client is not None and hasattr(client, "aclose"):
                await client.aclose()
        self.agent = None
        self.checkpointer = None

    def _require_ready(self) -> None:
        if self.agent is None or self.checkpointer is None:
            raise RuntimeError("Personal chief is not initialized")

    async def search_recipes(
        self, prompt: str | None, image: str | None, thread_id: str
    ) -> AsyncIterator[str]:
        self._require_ready()
        text = (prompt or "").strip()
        if not text and not image:
            yield "请提供食材描述或上传一张食材图片。"
            return

        content: str | list[dict[str, str]]
        if image:
            content = [
                {"type": "image", "url": image},
                {
                    "type": "text",
                    "text": text or "请识别图片中的食材并推荐菜谱。",
                },
            ]
        else:
            content = text

        try:
            async for chunk, _metadata in self.agent.astream(
                {"messages": [HumanMessage(content=content)]},
                {"configurable": {"thread_id": thread_id}},
                stream_mode="messages",
            ):
                if isinstance(chunk, AIMessageChunk) and chunk.content:
                    yield str(chunk.content)
        except Exception:
            logger.exception("recipe search failed for thread %s", thread_id)
            yield "信息检索失败，请稍后重试或手动输入食材列表。"

    async def clear_messages(self, thread_id: str) -> None:
        self._require_ready()
        await self.checkpointer.adelete_thread(thread_id)

    async def get_messages(self, thread_id: str) -> list[dict[str, str]]:
        self._require_ready()
        checkpoint = await self.checkpointer.aget(
            {"configurable": {"thread_id": thread_id}}
        )
        messages = (checkpoint or {}).get("channel_values", {}).get("messages", [])
        result: list[dict[str, str]] = []

        for msg in messages:
            if not msg.content:
                continue
            if isinstance(msg, HumanMessage):
                if isinstance(msg.content, list):
                    text = " ".join(
                        str(part.get("text", ""))
                        for part in msg.content
                        if isinstance(part, dict) and part.get("type") == "text"
                    )
                    image = next(
                        (
                            str(part.get("url"))
                            for part in msg.content
                            if isinstance(part, dict) and part.get("type") == "image"
                        ),
                        None,
                    )
                    entry = {"role": "user", "content": text}
                    if image:
                        entry["image_url"] = image
                    result.append(entry)
                else:
                    result.append({"role": "user", "content": str(msg.content)})
            elif isinstance(msg, AIMessage):
                result.append({"role": "assistant", "content": str(msg.content)})
        return result


personal_chief = PersonalChief()
