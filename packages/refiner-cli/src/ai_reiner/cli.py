"""
AI Reiner CLI - Main Interface
"""

import click
import sys
import os
from pathlib import Path
from typing import Optional, List
import time

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeRemainingColumn
from rich.panel import Panel
from rich.syntax import Syntax

from .client import ReinerClient
from .config import ReinerConfig
from .parser import parse_conversation_text, detect_document_type, guess_topic
from . import utils


console = Console()


def _select_input_source(sources: List[tuple]) -> Optional[tuple]:
    """
    Interactive input source selection with preview.

    Args:
        sources: List of (type, name, value) tuples

    Returns:
        Selected source tuple or None
    """
    from rich.table import Table

    console.print("\n[bold yellow]检测到多个输入源，请选择:[/bold]\n")

    # Show menu
    for i, (source_type, source_name, _) in enumerate(sources, 1):
        console.print(f"[cyan]{i}.[/cyan] {source_type}: {source_name}")

    console.print("")
    console.print("[dim]输入编号预览，按 Enter 使用第一个源，Ctrl+C 退出[/dim]\n")

    while True:
        try:
            choice = console.input("[bold]选择 > [/bold]")

            if not choice:
                # Default to first source
                console.print(f"[dim]使用第一个源: {sources[0][1]}[/dim]")
                return sources[0]

            # Check if it's a number
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(sources):
                    source_type, source_name, _ = sources[idx]

                    # Show preview
                    console.print("")
                    if source_type == "file":
                        preview_lines = utils.preview_file(source_name)
                    elif source_type == "clipboard":
                        preview_lines = utils.preview_clipboard()
                    else:  # stdin
                        preview_lines = utils.preview_stdin()

                    # Display preview with pagination
                    _display_preview_with_pagination(source_type, source_name, preview_lines)

                    # Ask for confirmation
                    console.print("")
                    confirm = console.input("[bold]使用此源? [Y/n] > [/bold]").strip().lower()
                    if confirm in ('', 'y', 'yes'):
                        return sources[idx]
                    elif confirm in ('n', 'no'):
                        continue
                    else:
                        # Show menu again
                        break

            console.print("[dim]请输入有效编号 (1-{})[/dim]".format(len(sources)))

        except (KeyboardInterrupt, EOFError):
            console.print("\n[yellow]已取消[/yellow]")
            return None
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")
            return None

    return None


def _display_preview_with_pagination(source_type: str, source_name: str, preview_lines: List[str]):
    """Display preview with simple pagination."""
    console.print(utils.format_preview(source_type, source_name, preview_lines))

    lines_per_page = 10
    total_lines = len(preview_lines)

    # Skip the indicator line if present
    content_lines = [l for l in preview_lines if not l.startswith("... (")]
    if any(l.startswith("... (") for l in preview_lines):
        total_lines = len(content_lines)

    if total_lines <= lines_per_page:
        return  # No pagination needed

    console.print("")
    console.print("[dim][n]下一页 [p]上一页 [q]退出预览[/dim]")

    current_page = 0
    total_pages = (total_lines + lines_per_page - 1) // lines_per_page

    while True:
        try:
            choice = console.input("[bold]> [/bold]").strip().lower()

            if choice == 'n':
                current_page = min(current_page + 1, total_pages - 1)
            elif choice == 'p':
                current_page = max(current_page - 1, 0)
            elif choice == 'q':
                break
            else:
                break

            # Show current page
            start_idx = current_page * lines_per_page
            end_idx = min(start_idx + lines_per_page, total_lines)

            console.print("")
            page_lines = content_lines[start_idx:end_idx]
            page_indicator = f"... (第 {current_page + 1}/{total_pages} 页)"
            page_lines.append(page_indicator)

            console.print(utils.format_preview(source_type, source_name, page_lines))
            console.print("")
            console.print("[dim][n]下一页 [p]上一页 [q]退出预览[/dim]")

        except (KeyboardInterrupt, EOFError):
            break


def get_client(config: ReinerConfig) -> ReinerClient:
    """Get configured client instance."""
    return ReinerClient(base_url=config.server_url, timeout=config.timeout)


@click.group()
@click.version_option(version="1.0.0")
@click.option("--config", "-c", type=click.Path(), help="Custom config file path")
@click.option("--server", "-s", help="Server URL (overrides config)")
@click.option("--debug", is_flag=True, help="Enable debug mode")
@click.pass_context
def cli(ctx, config: Optional[str], server: Optional[str], debug: bool):
    """
    AI Reiner - Capture and refine AI conversations into structured Markdown.

    \b
    Examples:
        reiner capture conversation.txt
        cat chat.txt | reiner capture -
        reiner capture notes.txt --type issue --topic "Login bug"
        reiner status
        reiner config
    """
    # Load configuration
    config_obj = ReinerConfig.from_env()

    if config:
        config_file = Path(config)
        if config_file.exists():
            file_config = ReinerConfig.from_file(config_file)
            config_obj.merge(file_config)

    # Override server URL if specified
    if server:
        config_obj.server_url = server

    # Store in context
    ctx.ensure_object(dict)
    ctx.obj["config"] = config_obj
    ctx.obj["debug"] = debug


@cli.command()
@click.argument("input", type=click.Path(exists=True, allow_dash=True), required=False)
@click.option("--type", "-t", type=click.Choice(["research", "design", "issue"]), help="Document type")
@click.option("--topic", help="Custom topic/title")
@click.option("--output", "-o", type=click.Path(), help="Output directory or filename")
@click.option("--format", type=click.Choice(["markdown", "json"]), default="markdown", help="Output format")
@click.option("--clipboard", is_flag=True, help="Read from clipboard instead of file")
@click.option("--refine/--no-refine", default=False, help="Whether to perform AI analysis (default: no)")
@click.pass_context
def capture(ctx, input: Optional[str], type: Optional[str], topic: Optional[str],
            output: Optional[str], format: str, clipboard: bool, refine: bool):
    """
    Capture a conversation and save it as Markdown.

    INPUT can be a file path, '-' for stdin, or use --clipboard for clipboard content.
    Use --refine to perform AI analysis (default: no).

    \b
    Examples:
        reiner capture --clipboard --topic "My Discussion"
        reiner capture chat.txt --refine
        cat chat.txt | reiner capture - --topic "Q&A"
    """
    config = ctx.obj["config"]

    # Collect all input sources
    input_sources = []

    if input:
        input_sources.append(("file", input, input))
    if clipboard:
        input_sources.append(("clipboard", "剪贴板", None))
    if not input and not clipboard:
        # Check if stdin has data
        if not sys.stdin.isatty():
            input_sources.append(("stdin", "标准输入", None))
        else:
            input_sources.append(("stdin", "标准输入", None))

    # Handle multiple input sources
    if len(input_sources) > 1:
        selected_source = _select_input_source(input_sources)
        if selected_source is None:
            console.print("[yellow]No source selected[/yellow]")
            raise click.Abort(1)
        source_type, source_name, source_value = selected_source
    else:
        source_type, source_name, source_value = input_sources[0]

    # Read input based on source type
    text = None
    if source_type == "file":
        input_path = Path(source_value)
        text = input_path.read_text(encoding="utf-8")
    elif source_type == "clipboard":
        text = utils.read_clipboard()
        if text is None or not text.strip():
            console.print(utils.get_clipboard_install_guide())
            raise click.Abort(1)
    else:  # stdin
        if sys.stdin.isatty():
            console.print("[dim]Reading conversation from stdin (Ctrl+D to finish)...")
            text = sys.stdin.read()
        else:
            text = sys.stdin.read()

    if not text.strip():
        console.print("[red]Error: No input provided[/red]")
        raise click.Abort(1)

    # Parse conversation
    messages = parse_conversation_text(text)

    if not messages:
        console.print("[red]Error: Could not parse conversation[/red]")
        raise click.Abort(1)

    # Detect document type
    if not type:
        type = detect_document_type(text, config.default_type) if config.auto_detect_type else config.default_type

    # Guess topic
    if not topic:
        topic = guess_topic(text, type)
        if not topic:
            topic = source_name

    # Show preview
    console.print(f"\n[bold]Document Type:[/bold] {type}")
    console.print(f"[bold]Topic:[/bold] {topic}")
    console.print(f"[bold]Messages:[/bold] {len(messages)}")
    console.print(f"[bold]Refine:[/bold] {'Yes' if refine else 'No (use --refine to enable)'}\n")

    # Generate output path
    output_path = utils.get_output_path(topic, output)

    # Decide whether to refine or just save
    if refine:
        # Perform capture and refine
        try:
            client = get_client(config)

            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console,
                transient=True,
            ) as progress:
                task = progress.add_task("Capturing and refining...", total=None)

                result = client.capture_and_refine(
                    messages=messages,
                    source="cli",
                    doc_type=type,
                    topic=topic,
                )

            markdown_path = result["markdown_path"]

        except Exception as e:
            console.print(f"[red]Error: {str(e)}[/red]")
            if ctx.obj["debug"]:
                import traceback
                console.print(traceback.format_exc())
            raise click.Abort(1)

    else:
        # Generate local markdown without LLM
        try:
            # Generate local markdown
            markdown_content = utils.generate_local_markdown(
                messages=messages,
                topic=topic,
                doc_type=type,
            )

            # Save to file
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(markdown_content, encoding="utf-8")

            # Save to database
            import uuid
            from datetime import datetime

            # We need to save to database to track this for later refine
            # But we can't do it through the API, so we'll just note it
            capture_id = f"local-{uuid.uuid4().hex[:8]}"

            markdown_path = str(output_path)

        except Exception as e:
            console.print(f"[red]Error: {str(e)}[/red]")
            if ctx.obj["debug"]:
                import traceback
                console.print(traceback.format_exc())
            raise click.Abort(1)

    # Show result
    console.print(f"\n✅ [green]Document saved[/green]")
    console.print(f"   📄 {markdown_path}")

    # Show refine prompt if not refined
    if not refine:
        console.print(f"\n[cyan]💡 提示: 使用以下命令进行 AI 归纳总结[/cyan]")
        console.print(f"   [dim]1. 查看捕获历史: reiner history[/dim]")
        console.print(f"   [dim]2. 使用 refine 命令: reiner refine <capture-id> --refine[/dim]")


@cli.command()
@click.argument("capture_id")
@click.option("--template", "-t", help="Custom template name")
@click.option("--output", "-o", type=click.Path(), help="Output directory or filename")
@click.pass_context
def refine(ctx, capture_id: str, template: Optional[str], output: Optional[str]):
    """
    Refine a previously captured conversation.

    Performs AI analysis on the saved conversation and generates a refined document.

    \b
    Examples:
        reiner refine abc-123-def
        reiner refine abc-123-def --template custom
        reiner refine abc-123-def -o ~/plans/summary.md
    """
    config = ctx.obj["config"]

    try:
        client = get_client(config)

        # First get the capture details to find original file
        with console.status("[bold yellow]Loading capture...", spinner="dots"):
            capture = client.get_capture(capture_id)

        if not capture:
            console.print(f"\n[red]Error: Capture {capture_id} not found[/red]")
            console.print("[cyan]Tip: Use 'reiner history' to see all captures[/cyan]")
            raise click.Abort(1)

        # Determine output path
        original_path = capture.get("original_path")
        if original_path:
            original_path = Path(original_path)
        else:
            # No original path, generate default
            original_path = utils.get_output_path(
                capture.get("topic", "untitled"),
                config.output_dir
            )

        # Generate refined output path
        if output:
            output_path = Path(output)
            if output_path.is_dir():
                # It's a directory, generate filename
                refined_path = utils.get_refined_output_path(
                    original_path.parent / (original_path.stem + ".md")
                )
                refined_path = output_path / refined_path.name
            else:
                # It's a file path
                refined_path = output_path
        else:
            refined_path = utils.get_refined_output_path(original_path)

        # Show info
        console.print(f"\n[bold]Refining:[/bold] {capture.get('topic', 'untitled')}")
        console.print(f"[bold]Source ID:[/bold] {capture_id}")
        console.print(f"[bold]Messages:[/bold] {capture['message_count']}\n")

        # Perform refine
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
            transient=True,
        ) as progress:
            task = progress.add_task("Refining with AI...", total=None)

            result = client.refine_conversation(
                capture_id=capture_id,
                template=template,
            )

        # Get the refined markdown path from result
        api_result_path = result.get("markdown_path")

        # If API returned a path, use it; otherwise use our generated path
        if api_result_path:
            markdown_path = api_result_path
            # If API path differs from ours, copy to our location
            if Path(api_result_path) != refined_path:
                import shutil
                refined_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(api_result_path, refined_path)
        else:
            markdown_path = str(refined_path)

        # Update database with refine status
        # Note: This would require a new API endpoint to update the database
        # For now, we'll just note it

    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        if ctx.obj["debug"]:
            import traceback
            console.print(traceback.format_exc())
        raise click.Abort(1)

    console.print(f"\n✅ [green]Refined document created[/green]")
    console.print(f"   📄 {markdown_path}")

    # Show stats if available
    if capture.get("refined_count", 0) > 0:
        count = capture["refined_count"] + 1
        console.print(f"\n[dim]此对话已 refine {count} 次[/dim]")


@cli.command()
@click.option("--limit", "-n", default=20, help="Maximum number of captures to show")
@click.option("--type", "-t", type=click.Choice(["research", "design", "issue"]), help="Filter by type")
@click.option("--offset", default=0, help="Number of captures to skip")
@click.pass_context
def history(ctx, limit: int, type: Optional[str], offset: int):
    """
    List captured conversations.

    \b
    Examples:
        reiner history
        reiner history -n 10
        reiner history --type issue
    """
    config = ctx.obj["config"]

    try:
        client = get_client(config)

        with console.status("[bold yellow]Loading capture history...", spinner="dots"):
            result = client.list_captures(
                limit=limit,
                offset=offset,
                doc_type=type,
            )

        captures = result.get("captures", [])
        total = result.get("total", 0)

        if not captures:
            console.print("\n[yellow]No captures found[/yellow]")
            console.print("\n[cyan]Tip: Use 'reiner capture' to create a new capture[/cyan]")
            return

        # Display captures
        console.print(f"\n[bold]Capture History[/bold] ({total} total)\n")

        for i, capture in enumerate(captures, 1):
            # Format ID (shorten for display)
            capture_id = capture["id"]
            short_id = capture_id[:8] + "..." if len(capture_id) > 11 else capture_id

            # Format type with emoji
            type_emoji = {
                "research": "🔬",
                "design": "🎨",
                "issue": "🐛",
            }.get(capture["type"], "📄")

            # Format date
            from datetime import datetime
            created = datetime.fromisoformat(capture["created_at"])
            date_str = created.strftime("%Y-%m-%d %H:%M")

            # Refine status
            refined = capture.get("refined", False)
            refined_count = capture.get("refined_count", 0)
            refine_indicator = "✅" if refined else "⏳"
            refine_info = f" {refine_indicator}" if not refined else f" {refine_indicator} (v{refined_count})"

            console.print(f"{i}. {type_emoji} [cyan]{short_id}[/cyan]{refine_info}")
            console.print(f"   Type: {capture['type']}")
            console.print(f"   Topic: {capture.get('topic', 'N/A')}")
            console.print(f"   Messages: {capture['message_count']}")
            console.print(f"   Created: {date_str}")
            console.print(f"   Source: {capture['source']}")

            if i < len(captures):
                console.print()

        # Show pagination info
        if total > limit:
            remaining = total - offset - limit
            if remaining > 0:
                console.print(f"\n[dim]Showing {offset + 1}-{offset + len(captures)} of {total}[/dim]")
                console.print(f"[cyan]Use --offset {offset + limit} to see more[/cyan]")

    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        if ctx.obj["debug"]:
            import traceback
            console.print(traceback.format_exc())
        raise click.Abort(1)


@cli.command()
@click.argument("capture_id")
@click.pass_context
def show(ctx, capture_id: str):
    """
    Show details of a captured conversation.

    \b
    Examples:
        reiner show abc-123-def
    """
    config = ctx.obj["config"]

    try:
        client = get_client(config)

        with console.status("[bold yellow]Loading capture...", spinner="dots"):
            capture = client.get_capture(capture_id)

        # Display metadata
        console.print(f"\n[bold]Capture Details[/bold]\n")
        console.print(f"[cyan]ID:[/cyan] {capture['id']}")
        console.print(f"[cyan]Type:[/cyan] {capture['type']}")
        console.print(f"[cyan]Topic:[/cyan] {capture.get('topic', 'N/A')}")
        console.print(f"[cyan]Source:[/cyan] {capture['source']}")
        console.print(f"[cyan]Created:[/cyan] {capture['created_at']}")

        if capture.get("tags"):
            console.print(f"[cyan]Tags:[/cyan] {', '.join(capture['tags'])}")

        # Context
        context = capture.get("context", {})
        if context:
            console.print(f"\n[bold]Context[/bold]")
            for key, value in context.items():
                if value:
                    console.print(f"  {key}: {value}")

        # Messages preview
        messages = capture.get("messages", [])
        console.print(f"\n[bold]Messages[/bold] ({len(messages)} total)\n")

        for i, msg in enumerate(messages[:5], 1):
            role_emoji = "👤" if msg["role"] == "user" else "🤖"
            content = msg["content"][:100]
            if len(msg["content"]) > 100:
                content += "..."

            console.print(f"{i}. {role_emoji} [bold]{msg['role'].title()}:[/bold]")
            console.print(f"   {content}\n")

        if len(messages) > 5:
            console.print(f"[dim]... and {len(messages) - 5} more messages[/dim]")
            console.print(f"\n[cyan]Use full capture ID to refine:[/cyan]")
            console.print(f"  reiner refine {capture['id']}")

    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        if ctx.obj["debug"]:
            import traceback
            console.print(traceback.format_exc())
        raise click.Abort(1)


@cli.command()
@click.pass_context
def status(ctx):
    """Show server status and configuration."""
    config = ctx.obj["config"]

    try:
        client = get_client(config)

        # Health check
        with console.status("[bold yellow]Connecting to server...", spinner="dots"):
            health = client.health_check()
            server_config = client.get_config()

        # Display status
        console.print("\n[bold green]✓ Server Status: Online[/bold green]")
        console.print(f"   Version: {health.get('version', 'unknown')}")
        console.print(f"   URL: {config.server_url}\n")

        # Configuration
        server_cfg = server_config.get("config", {})
        console.print("[bold]Server Configuration:[/bold]")
        console.print(f"   Provider: {server_cfg.get('llm_provider', 'unknown')}")
        console.print(f"   Model: {server_cfg.get('llm_model', 'unknown')}")
        console.print(f"   Output: {server_cfg.get('output_dir', 'unknown')}")

    except Exception as e:
        console.print(f"\n[bold red]✗ Server Status: Offline[/bold red]")
        console.print(f"   Error: {str(e)}")
        console.print(f"\n[cyan]Tip: Start the server with:[/cyan]")
        console.print("   cd packages/refiner-server/src")
        console.print("   python main.py")
        raise click.Abort(1)


@cli.group()
def config():
    """Manage configuration."""
    pass


@config.command("get")
@click.argument("key", required=False)
@click.pass_context
def config_get(ctx, key: Optional[str]):
    """Get configuration value(s)."""
    _show_config(ctx.obj["config"], key)


@config.command("list")
@click.pass_context
def config_list(ctx):
    """List all configuration."""
    _show_config(ctx.obj["config"], None)


def _show_config(config_obj, key: Optional[str]):
    """Show configuration value(s)."""
    if key:
        value = getattr(config_obj, key, None)
        console.print(f"{key} = {value}")
    else:
        # Show all config
        console.print("[bold]Current Configuration:[/bold]\n")
        for field in config_obj.__dataclass_fields__:
            value = getattr(config_obj, field)
            console.print(f"  {field}: {value}")


@config.command("set")
@click.argument("key")
@click.argument("value")
@click.option("--global", "-g", is_flag=True, help="Write to global config file")
@click.pass_context
def config_set(ctx, key: str, value: str, global_flag: bool):
    """Set configuration value."""
    config_obj = ctx.obj["config"]

    if not hasattr(config_obj, key):
        console.print(f"[red]Error: Unknown config key: {key}[/red]")
        raise click.Abort(1)

    # Convert value
    if value.lower() in ("true", "yes"):
        value = True
    elif value.lower() in ("false", "no"):
        value = False
    elif value.isdigit():
        value = int(value)

    setattr(config_obj, key, value)

    # Save to file
    if global_flag:
        config_obj.to_file()
        console.print(f"✓ Saved {key} = {value} to ~/.refiner/config.yaml")
    else:
        console.print(f"✓ Set {key} = {value} (session only)")
        console.print("  Use --global to save permanently.")


@config.command("edit")
@click.pass_context
def config_edit(ctx):
    """Edit configuration file."""
    config_path = Path.home() / ".refiner" / "config.yaml"

    if not config_path.exists():
        # Create default config
        ReinerConfig().to_file()

    # Open in editor
    import subprocess
    editor = os.getenv("EDITOR", "vi")
    subprocess.run([editor, str(config_path)])


@cli.command()
@click.option("--force", "-f", is_flag=True, help="Overwrite existing config")
def init(force: bool):
    """Initialize configuration file."""
    config_path = Path.home() / ".refiner" / "config.yaml"

    if config_path.exists() and not force:
        console.print(f"[yellow]Config file already exists: {config_path}[/yellow]")
        console.print("Use --force to overwrite.")
        raise click.Abort(1)

    # Create default config
    default_config = ReinerConfig()
    default_config.to_file()

    console.print(f"✓ Created config file: {config_path}")
    console.print("\n[cyan]Edit with:[/cyan]")
    console.print(f"  {sys.argv[0]} config edit")


def main():
    """Main entry point."""
    cli(obj={}, show_default=True)


if __name__ == "__main__":
    main()
