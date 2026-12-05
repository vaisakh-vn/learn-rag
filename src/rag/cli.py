"""Command-line interface. Pipeline commands are added as each phase is built."""

import urllib.error
import urllib.request

import typer

from rag import __version__
from rag.config import Settings, get_settings

app = typer.Typer(no_args_is_help=True, add_completion=False)


@app.callback()
def main() -> None:
    """RAG from scratch: ingest documents, retrieve passages, answer with citations."""


def _reachable(url: str) -> bool:
    try:
        with urllib.request.urlopen(url, timeout=3) as response:
            return bool(200 <= response.status < 300)
    except (urllib.error.URLError, TimeoutError, OSError):
        return False


def _report(label: str, ok: bool, detail: str) -> bool:
    text, colour = ("ok  ", typer.colors.GREEN) if ok else ("FAIL", typer.colors.RED)
    typer.echo(f"  [{typer.style(text, fg=colour)}] {label}: {detail}")
    return ok


def _check_llm(settings: Settings) -> bool:
    if settings.llm_provider == "claude":
        return _report(
            "Claude",
            settings.has_anthropic_api_key,
            f"model {settings.claude_model}, ANTHROPIC_API_KEY "
            + ("is set" if settings.has_anthropic_api_key else "is not set"),
        )
    ok = _reachable(f"{settings.ollama_host}/api/version")
    return _report(
        "Ollama",
        ok,
        f"model {settings.ollama_model}, server {settings.ollama_host} "
        + ("is reachable" if ok else "is not reachable"),
    )


@app.command()
def check() -> None:
    """Show the active settings and test that the services they point to are reachable."""
    settings = get_settings()
    typer.echo(f"rag {__version__}")
    typer.echo(f"  LLM provider:    {settings.llm_provider}")
    typer.echo(f"  Embedding model: {settings.embedding_model}")
    typer.echo(f"  Reranker model:  {settings.reranker_model}")
    typer.echo("")

    qdrant_ok = _reachable(f"{settings.qdrant_url}/readyz")
    results = [
        _report("Qdrant", qdrant_ok, settings.qdrant_url),
        _check_llm(settings),
    ]
    if not all(results):
        raise typer.Exit(code=1)
