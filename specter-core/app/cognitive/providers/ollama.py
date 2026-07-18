import os
import time
import json
import httpx
import yaml
from typing import List, Generator, Any, Optional
from app.cognitive.providers.base import BaseProvider
from app.cognitive.schemas import ReasoningRequest, ReasoningResponse, ProviderHealth, ModelMetadata, TokenUsage
from app.cognitive.exceptions import (
    ProviderException, ProviderConnectionException, ProviderTimeoutException
)

class OllamaProvider(BaseProvider):
    """Production local Ollama inference provider."""

    def __init__(self, model_name: str = "llama3:latest"):
        self.model_name = model_name
        self.host = "http://localhost:11434"
        self.timeout = 120.0
        self.keep_alive = "5m"
        self._is_active = False
        self._metadata_cache: Optional[ModelMetadata] = None

    def _load_config(self) -> None:
        """Loads provider configuration parameters from providers.yaml."""
        # Config path points to specter-core/app/config/providers.yaml
        current_dir = os.path.dirname(os.path.abspath(__file__))
        config_path = os.path.join(current_dir, "..", "..", "config", "providers.yaml")
        if os.path.exists(config_path):
            try:
                with open(config_path, "r") as f:
                    config = yaml.safe_load(f)
                    ollama_config = config.get("ollama", {})
                    self.host = ollama_config.get("host", self.host)
                    self.timeout = float(ollama_config.get("timeout", self.timeout))
                    self.keep_alive = ollama_config.get("keep_alive", "5m")
                    # If config specifies a default model, we can use it if none was explicitly passed
                    if "model" in ollama_config and self.model_name == "llama3:latest":
                        self.model_name = ollama_config["model"]
            except Exception:
                pass

    def _request_with_retry(self, method: str, path: str, json_data: Any = None, stream: bool = False) -> Any:
        """Executes requests with exponential backoff retry policies."""
        url = f"{self.host}{path}"
        max_retries = 3
        initial_delay = 0.5

        for attempt in range(max_retries):
            try:
                if stream:
                    client = httpx.Client(timeout=self.timeout)
                    req = client.build_request(method, url, json=json_data)
                    resp = client.send(req, stream=True)
                    resp.raise_for_status()
                    return client, resp
                else:
                    with httpx.Client(timeout=self.timeout) as client:
                        resp = client.request(method, url, json=json_data)
                        resp.raise_for_status()
                        return resp.json()
            except (httpx.ConnectError, httpx.ConnectTimeout) as e:
                if attempt == max_retries - 1:
                    raise ProviderConnectionException(f"Ollama connection failed after {max_retries} attempts: {e}")
                time.sleep(initial_delay * (2 ** attempt))
            except httpx.TimeoutException as e:
                if attempt == max_retries - 1:
                    raise ProviderTimeoutException(f"Ollama request timed out after {max_retries} attempts: {e}")
                time.sleep(initial_delay * (2 ** attempt))
            except httpx.HTTPStatusError as e:
                if attempt == max_retries - 1:
                    raise ProviderException(f"Ollama returned HTTP status {e.response.status_code}: {e.response.text}")
                time.sleep(initial_delay * (2 ** attempt))
            except Exception as e:
                if attempt == max_retries - 1:
                    raise ProviderException(f"Ollama request failed: {e}")
                time.sleep(initial_delay * (2 ** attempt))

    def _fetch_model_metadata(self) -> ModelMetadata:
        """Fetches dynamic details from the local Ollama show endpoint."""
        try:
            # Check availability first
            available_models = self.discover_models()
            if self.model_name not in available_models:
                # If model is e.g. 'llama3' but Ollama has 'llama3:latest'
                matching = [m for m in available_models if m.startswith(self.model_name)]
                if matching:
                    self.model_name = matching[0]

            show_data = self._request_with_retry("POST", "/api/show", json_data={"name": self.model_name})
            details = show_data.get("details", {})
            family = details.get("family", "llama")
            param_size = details.get("parameter_size", "unknown")
            
            # Map context length from details
            context_window = 8192
            if "context_length" in details:
                context_window = int(details["context_length"])
            elif "context_window" in details:
                context_window = int(details["context_window"])

            return ModelMetadata(
                name=self.model_name,
                provider="ollama",
                context_window=context_window,
                family=family,
                supports_chat=True,
                supports_embeddings=True,
                supports_streaming=True,
                parameter_size=param_size,
                capabilities=["system_instructions"]
            )
        except Exception:
            # Fallback metadata if Ollama is unreachable during initialize
            return ModelMetadata(
                name=self.model_name,
                provider="ollama",
                context_window=8192,
                family="llama",
                supports_chat=True,
                supports_embeddings=True,
                supports_streaming=True,
                parameter_size="8B",
                capabilities=["system_instructions"]
            )

    def initialize(self) -> None:
        self._load_config()
        self._is_active = True
        self._metadata_cache = self._fetch_model_metadata()

    def shutdown(self) -> None:
        self._is_active = False
        self._metadata_cache = None

    def health(self) -> ProviderHealth:
        if not self._is_active:
            return ProviderHealth(status="unhealthy", last_check_time=time.time(), message="Provider not initialized.")
        try:
            start_time = time.perf_counter()
            with httpx.Client(timeout=10.0) as client:
                resp = client.get(f"{self.host}/")
                resp.raise_for_status()
            latency = time.perf_counter() - start_time
            return ProviderHealth(status="healthy", last_check_time=time.time(), message="Ollama daemon online.", latency=latency)
        except Exception as e:
            return ProviderHealth(status="unhealthy", last_check_time=time.time(), message=f"Ollama connection check failed: {e}", latency=99.9)

    def discover_models(self) -> List[str]:
        """Discovers list of names of running models in Ollama."""
        try:
            data = self._request_with_retry("GET", "/api/tags")
            models = data.get("models", [])
            return [m["name"] for m in models]
        except Exception as e:
            raise ProviderException(f"Failed to discover Ollama models: {e}")

    def generate(self, request: ReasoningRequest) -> ReasoningResponse:
        if not self._is_active:
            raise ProviderException("Ollama provider not initialized.")

        system_msg = {"role": "system", "content": request.system_prompt}
        messages_payload = [system_msg]
        for msg in request.messages:
            messages_payload.append({"role": msg.role, "content": msg.content})

        payload = {
            "model": self.model_name,
            "messages": messages_payload,
            "stream": False,
            "options": {
                "num_ctx": self._metadata_cache.context_window if self._metadata_cache else 8192
            }
        }

        response_data = self._request_with_retry("POST", "/api/chat", json_data=payload)
        
        message_out = response_data.get("message", {})
        content = message_out.get("content", "")
        
        prompt_eval = response_data.get("prompt_eval_count", 0)
        eval_count = response_data.get("eval_count", 0)
        
        usage = TokenUsage(
            input_tokens=prompt_eval,
            output_tokens=eval_count,
            total_tokens=prompt_eval + eval_count
        )

        return ReasoningResponse(
            content=content,
            finish_reason="stop",
            token_usage=usage
        )

    def stream(self, request: ReasoningRequest) -> Generator[ReasoningResponse, None, None]:
        if not self._is_active:
            raise ProviderException("Ollama provider not initialized.")

        system_msg = {"role": "system", "content": request.system_prompt}
        messages_payload = [system_msg]
        for msg in request.messages:
            messages_payload.append({"role": msg.role, "content": msg.content})

        payload = {
            "model": self.model_name,
            "messages": messages_payload,
            "stream": True,
            "options": {
                "num_ctx": self._metadata_cache.context_window if self._metadata_cache else 8192
            }
        }

        client = None
        resp = None
        try:
            client, resp = self._request_with_retry("POST", "/api/chat", json_data=payload, stream=True)
            for line in resp.iter_lines():
                if not line:
                    continue
                chunk_data = json.loads(line)
                message_chunk = chunk_data.get("message", {})
                content = message_chunk.get("content", "")
                
                done = chunk_data.get("done", False)
                usage = None
                if done:
                    prompt_eval = chunk_data.get("prompt_eval_count", 0)
                    eval_count = chunk_data.get("eval_count", 0)
                    usage = TokenUsage(
                        input_tokens=prompt_eval,
                        output_tokens=eval_count,
                        total_tokens=prompt_eval + eval_count
                    )
                
                yield ReasoningResponse(
                    content=content,
                    finish_reason="stop" if done else "",
                    token_usage=usage
                )
        except Exception as e:
            raise ProviderException(f"Streaming failed: {e}")
        finally:
            if resp:
                resp.close()
            if client:
                client.close()

    def embed(self, texts: List[str]) -> List[List[float]]:
        if not self._is_active:
            raise ProviderException("Ollama provider not initialized.")

        embeddings = []
        for text in texts:
            payload = {
                "model": self.model_name,
                "prompt": text
            }
            resp_data = self._request_with_retry("POST", "/api/embeddings", json_data=payload)
            embeddings.append(resp_data.get("embedding", []))
        return embeddings

    def metadata(self) -> ModelMetadata:
        if self._metadata_cache:
            return self._metadata_cache
        return self._fetch_model_metadata()

    def supports(self, capability: str) -> bool:
        meta = self.metadata()
        if capability == "streaming":
            return meta.supports_streaming
        elif capability == "embeddings":
            return meta.supports_embeddings
        return capability in meta.capabilities
