"""Generator backed by Claude (Anthropic API).

Credentials: `ant auth login` or the ANTHROPIC_API_KEY environment variable.
"""

from __future__ import annotations

from ..models import SearchResult
from . import NO_SUPPORT_MARKER, Generation, GenerationError, label_context
from .prompts import SYSTEM_PROMPT, USER_TEMPLATE


class ClaudeGenerator:
    name = "claude"

    def __init__(self, model: str = "claude-opus-5-5", effort: str = "low", max_tokens: int = 2048, client=None):
        import anthropic

        self._anthropic = anthropic
        self.client = client or anthropic.Anthropic()
        self.model = model
        self.effort = effort
        self.max_tokens = max_tokens

    def generate(self, question: str, results: list[SearchResult]) -> Generation:
        a = self._anthropic
        try:
            response = self.client.beta.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                system=SYSTEM_PROMPT,
                output_config={"effort": self.effort},
                # If a safety classifier declines the request, the API retries it on another
                # model within the same call.
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
                messages=[
                    {"role": "user", "content": USER_TEMPLATE.format(context=label_context(results), question=question)}
                ],
            )
        except a.AuthenticationError as e:
            raise GenerationError("Invalid or missing Anthropic credentials (ant auth login or ANTHROPIC_API_KEY).") from e
        except a.RateLimitError as e:
            raise GenerationError("API rate limit reached; try again later.") from e
        except a.APIStatusError as e:
            raise GenerationError(f"The API returned error {e.status_code}: {e.message}") from e
        except a.APIConnectionError as e:
            raise GenerationError("Could not connect to the Anthropic API.") from e

        details = {
            "request_id": getattr(response, "_request_id", None),
            "model": response.model,
            "input_tokens": response.usage.input_tokens,
            "output_tokens": response.usage.output_tokens,
            "stop_reason": response.stop_reason,
        }
        if response.stop_reason == "refusal":
            return Generation("", abstained=True, reason="model_refusal", details=details)

        text = "".join(b.text for b in response.content if b.type == "text").strip()
        if text.upper().startswith(NO_SUPPORT_MARKER):
            explanation = text[len(NO_SUPPORT_MARKER):].strip(" :\n")
            return Generation(explanation, abstained=True, reason="model_no_support", details=details)
        if response.stop_reason == "max_tokens":
            details["warning"] = "answer truncated by max_tokens"
        return Generation(text, details=details)
