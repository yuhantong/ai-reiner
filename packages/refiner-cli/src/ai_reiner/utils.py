"""
AI Reiner Utility Functions

Utility functions for clipboard, file preview, and local operations.
"""

import subprocess
import platform
import logging
from typing import Optional, List
from pathlib import Path

logger = logging.getLogger(__name__)


def read_clipboard() -> Optional[str]:
    """
    Read text from clipboard.
    Supports cross-platform access including WSL to Windows clipboard.

    Returns:
        Clipboard content as string, or None if unavailable
    """
    system = platform.system()

    try:
        if system == "Darwin":  # macOS
            try:
                result = subprocess.run(
                    ["pbpaste"],
                    capture_output=True,
                    text=True,
                    timeout=5,
                    check=False
                )
                if result.returncode == 0:
                    content = result.stdout.strip()
                    if content:
                        return content
            except FileNotFoundError:
                pass  # pbpaste not available

        elif system == "Linux":
            # Check if running in WSL
            is_wsl = Path("/proc/version").exists() and "microsoft" in Path("/proc/version").read_text().lower()

            if is_wsl:
                # Try wslu/wsl-clipboard first (WSL → Windows clipboard)
                try:
                    result = subprocess.run(
                        ["wslpaste"],
                        capture_output=True,
                        text=True,
                        timeout=5,
                        check=False
                    )
                    if result.returncode == 0 and result.stdout.strip():
                        return result.stdout.strip()
                except FileNotFoundError:
                    pass  # wslpaste not installed, continue to fallback

                # Fall back to PowerShell (WSL → Windows clipboard)
                try:
                    result = subprocess.run(
                        ["powershell.exe", "-Command", "Get-Clipboard"],
                        capture_output=True,
                        timeout=5,
                        check=False
                    )
                    if result.returncode == 0 and result.stdout:
                        # Try multiple encodings: UTF-8, GBK (Chinese Windows), UTF-16LE (PowerShell)
                        content = None
                        for encoding in ('utf-8', 'gbk', 'utf-16-le'):
                            try:
                                content = result.stdout.decode(encoding).replace("\r\n", "\n").replace("\r", "\n").strip()
                                if content:
                                    break
                            except UnicodeDecodeError:
                                continue
                        if content:
                            return content
                except FileNotFoundError:
                    pass  # PowerShell not available

            # Try Wayland (wl-paste)
            try:
                result = subprocess.run(
                    ["wl-paste"],
                    capture_output=True,
                    text=True,
                    timeout=5,
                    check=False
                )
                if result.returncode == 0:
                    content = result.stdout.strip()
                    if content:  # wl-paste succeeded
                        return content
            except FileNotFoundError:
                pass  # wl-paste not installed

            # Try X11 (xclip)
            try:
                result = subprocess.run(
                    ["xclip", "-selection", "clipboard", "-o"],
                    capture_output=True,
                    text=True,
                    timeout=5,
                    check=False
                )
                if result.returncode == 0:
                    content = result.stdout.strip()
                    if content:
                        return content
            except FileNotFoundError:
                pass  # xclip not installed

        elif system == "Windows":
            try:
                result = subprocess.run(
                    ["powershell", "-Command", "Get-Clipboard"],
                    capture_output=True,
                    timeout=5,
                    check=False
                )
                if result.returncode == 0 and result.stdout:
                    # Try multiple encodings: UTF-8, GBK (Chinese Windows), UTF-16LE (PowerShell)
                    content = None
                    for encoding in ('utf-8', 'gbk', 'utf-16-le'):
                        try:
                            content = result.stdout.decode(encoding).strip()
                            if content:
                                break
                        except UnicodeDecodeError:
                            continue
                    if content:
                        return content
            except FileNotFoundError:
                pass  # PowerShell not available

        return None

    except FileNotFoundError:
        return None
    except Exception as e:
        logger.error(f"Error reading clipboard: {e}")
        return None


def check_clipboard_tool() -> tuple[bool, str]:
    """
    Check if clipboard tool is available.
    Supports WSL environment detection.

    Returns:
        Tuple of (available, install_instructions)
    """
    system = platform.system()

    if system == "Darwin":  # macOS
        return True, "pbpaste (built-in)"

    elif system == "Linux":
        # Check if running in WSL
        is_wsl = Path("/proc/version").exists() and "microsoft" in Path("/proc/version").read_text().lower()

        if is_wsl:
            # Check for wsl-clipboard
            if subprocess.run(
                ["which", "wslpaste"],
                capture_output=True,
                timeout=3
            ).returncode == 0:
                return True, "wslpaste (WSL clipboard bridge)"

            # WSL but no wslu - can still use PowerShell
            return True, "PowerShell (WSL → Windows clipboard)"

        # Native Linux - Check for wl-paste (Wayland)
        if subprocess.run(
            ["which", "wl-paste"],
            capture_output=True
        ).returncode == 0:
            return True, "wl-paste (installed)"

        # Check for xclip (X11)
        if subprocess.run(
            ["which", "xclip"],
            capture_output=True
        ).returncode == 0:
            return True, "xclip (installed)"

        # Neither available
        return False, """Linux (X11): sudo apt install xclip
Linux (Wayland): sudo apt install wl-clipboard
WSL: sudo apt install wslu"""

    elif system == "Windows":
        return True, "PowerShell (built-in)"

    return False, "Unknown platform"


def get_clipboard_install_guide() -> str:
    """Get installation guide for clipboard tools."""
    available, guide = check_clipboard_tool()

    if available:
        return ""

    return f"""⚠️  无法读取剪贴板

请安装剪贴板工具：

{guide}

macOS: pbpaste (系统自带)
Windows: PowerShell (系统自带)

WSL 用户:
  方案 1 (推荐): sudo apt install wslu
  方案 2: 已内置 PowerShell 支持

Linux (X11): sudo apt install xclip
Linux (Wayland): sudo apt install wl-clipboard
"""


def preview_file(file_path: str, lines: int = 10) -> List[str]:
    """
    Preview first N lines of a file.

    Args:
        file_path: Path to the file
        lines: Number of lines to preview

    Returns:
        List of lines
    """
    try:
        path = Path(file_path)
        if not path.exists():
            return [f"文件不存在: {file_path}"]

        content = path.read_text(encoding="utf-8")
        file_lines = content.splitlines()

        # Show first N lines
        preview_lines = file_lines[:lines]

        # Add indicator if there are more lines
        if len(file_lines) > lines:
            preview_lines.append(f"... (还有 {len(file_lines) - lines} 行)")

        return preview_lines

    except Exception as e:
        return [f"读取失败: {e}"]


def preview_clipboard(lines: int = 10) -> List[str]:
    """
    Preview clipboard content.

    Args:
        lines: Number of lines to preview

    Returns:
        List of lines
    """
    content = read_clipboard()

    if content is None:
        available, guide = check_clipboard_tool()
        if not available:
            return ["剪贴板工具未安装", guide.split('\n')[0]]
        return ["剪贴板为空或包含非文本内容"]

    if not content:
        return ["剪贴板为空"]

    content_lines = content.splitlines()
    preview_lines = content_lines[:lines]

    # Add indicator if there are more lines
    if len(content_lines) > lines:
        preview_lines.append(f"... (还有 {len(content_lines) - lines} 行)")

    return preview_lines


def preview_stdin(lines: int = 10) -> List[str]:
    """
    Preview stdin content (non-blocking).

    Args:
        lines: Number of lines to preview

    Returns:
        List of lines
    """
    import sys

    # Check if stdin has data
    if sys.stdin.isatty():
        return ["(等待输入)"]

    try:
        # Read available content
        content = sys.stdin.read()
        if not content:
            return ["(无输入)"]

        content_lines = content.splitlines()
        preview_lines = content_lines[:lines]

        if len(content_lines) > lines:
            preview_lines.append(f"... (还有 {len(content_lines) - lines} 行)")

        return preview_lines

    except Exception as e:
        return [f"读取失败: {e}"]


def format_preview(
    source_type: str,
    source_name: str,
    preview_lines: List[str],
    page_num: int = 1,
    total_pages: int = 1
) -> str:
    """
    Format preview content for display.

    Args:
        source_type: Type of source (file, clipboard, stdin)
        source_name: Name/description of the source
        preview_lines: Lines to display
        page_num: Current page number
        total_pages: Total pages

    Returns:
        Formatted preview string
    """
    lines = []
    lines.append(f"📄 {source_type}: {source_name}")

    if total_pages > 1:
        lines.append(f"   第 {page_num}/{total_pages} 页")

    lines.append("")

    for line in preview_lines:
        lines.append(f"   {line}")

    return "\n".join(lines)


def paginate_preview(content_lines: List[str], lines_per_page: int = 10):
    """
    Generate paginated preview content.

    Args:
        content_lines: All content lines
        lines_per_page: Lines per page

    Yields:
        Tuples of (page_lines, page_num, total_pages)
    """
    total_pages = (len(content_lines) + lines_per_page - 1) // lines_per_page

    for page_num in range(total_pages):
        start_idx = page_num * lines_per_page
        end_idx = start_idx + lines_per_page
        page_lines = content_lines[start_idx:end_idx]

        # Add pagination info
        if total_pages > 1:
            indicator = f"... (第 {page_num + 1}/{total_pages} 页，使用 n/p 翻页)"
            if end_idx < len(content_lines):
                page_lines.append(indicator)

        yield page_lines, page_num + 1, total_pages


def generate_local_markdown(
    messages: List[dict],
    topic: str,
    doc_type: str = "research",
    tags: Optional[List[str]] = None
) -> str:
    """
    Generate local markdown without LLM analysis.

    Args:
        messages: List of message dicts with 'role' and 'content'
        topic: Document topic/title
        doc_type: Document type (enum value or string)
        tags: Optional tags

    Returns:
        Markdown content
    """
    from datetime import datetime

    # Handle enum values
    if hasattr(doc_type, 'value'):
        doc_type_str = doc_type.value
    else:
        doc_type_str = str(doc_type)

    type_emoji = {
        "research": "🔬",
        "design": "🎨",
        "issue": "🐛",
    }.get(doc_type_str, "📄")

    type_name_map = {
        "research": "研究",
        "design": "设计",
        "issue": "问题",
    }
    type_name = type_name_map.get(doc_type_str, doc_type_str)

    lines = []
    lines.append(f"# {topic}")
    lines.append("")
    lines.append(f"{type_emoji} **类型**: {type_name}")
    lines.append(f"**日期**: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

    if tags:
        lines.append(f"**标签**: {', '.join(tags)}")

    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 对话内容")
    lines.append("")

    for i, msg in enumerate(messages, 1):
        role_emoji = "👤" if msg["role"] == "user" else "🤖"
        role_name = "用户" if msg["role"] == "user" else "助手"

        lines.append(f"### {i}. {role_emoji} {role_name}")
        lines.append("")
        lines.append(msg["content"])
        lines.append("")

    lines.append("---")
    lines.append("")
    lines.append("*此文档由 AI Reiner 自动生成，未经过 AI 归纳总结*")

    return "\n".join(lines)


def get_output_path(topic: str, output_dir: Optional[str] = None) -> Path:
    """
    Generate output file path for markdown.

    Args:
        topic: Document topic
        output_dir: Custom output directory

    Returns:
        Path object for the output file
    """
    from datetime import datetime

    # Default output directory
    if output_dir is None:
        output_dir = Path.home() / "AI_Knowledge"
    else:
        output_dir = Path(output_dir)

    # Create date-based subdirectory
    date_str = datetime.now().strftime("%Y-%m")
    output_dir = output_dir / date_str
    output_dir.mkdir(parents=True, exist_ok=True)

    # Sanitize topic for filename
    safe_topic = topic.replace("/", "-").replace("\\", "-")
    safe_topic = "".join(c for c in safe_topic if c.isalnum() or c in (' ', '-', '_', '.'))
    safe_topic = safe_topic.strip()

    # Generate filename
    date_prefix = datetime.now().strftime("%Y-%m-%d")
    filename = f"{date_prefix}-{safe_topic}.md"

    return output_dir / filename


def get_refined_output_path(original_path: Path) -> Path:
    """
    Generate output file path for refined document.

    Args:
        original_path: Path to the original markdown file

    Returns:
        Path object for the refined output file
    """
    # Insert "-refined" before the extension
    stem = original_path.stem
    suffix = original_path.suffix

    # Check if already refined
    if stem.endswith("-refined"):
        # Already refined, add version number
        base_stem = stem[:-8]  # Remove "-refined"
        # Check if version number exists
        import re
        match = re.search(r'-v(\d+)$', base_stem)
        if match:
            version = int(match.group(1)) + 1
            new_stem = base_stem[:match.start()] + f"-v{version}"
        else:
            new_stem = base_stem + "-v2"
        return original_path.parent / f"{new_stem}{suffix}"

    return original_path.parent / f"{stem}-refined{suffix}"
