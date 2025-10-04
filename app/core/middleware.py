from typing import List, Callable, Awaitable
from ..models.schemas import UnifiedMessage, HandlerResult
from ..logger import logger
import asyncio

# Middleware function type
MiddlewareCallable = Callable[[UnifiedMessage], Awaitable[HandlerResult]]

class MiddlewarePipeline:
    def __init__(self):
        self._middlewares: List[MiddlewareCallable] = []

    def add(self, fn: MiddlewareCallable):
        self._middlewares.append(fn)

    async def run(self, message: UnifiedMessage) -> HandlerResult:
        """Run middlewares in order. Each middleware returns HandlerResult.
           If a middleware sets handled=True, pipeline may stop or continue based on design.
        """
        final_result = HandlerResult(handled=False)
        for fn in self._middlewares:
            try:
                res = await fn(message)
            except Exception as e:
                logger.exception("Middleware error: %s", e)
                continue
            if res:
                # merge results; last write wins for response but escalate flags bubbled
                final_result.escalate = final_result.escalate or res.escalate
                if res.handled:
                    final_result.handled = True
                    final_result.response = res.response or final_result.response
                    # Stop the pipeline early on handled
                    break
                # continue if not handled
        return final_result
