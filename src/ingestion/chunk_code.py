import ast
import re
from pathlib import Path


MAX_CHUNK_TOKENS = 400  # ~400 tokens per chunk


# ─────────────────────────────────────────────
# Python AST-based chunking
# ─────────────────────────────────────────────

def chunk_python(file_info: dict) -> list[dict]:
    """Chunk Python files using AST — by class and function."""
    chunks = []
    source = file_info["content"]
    filepath = file_info["path"]

    try:
        tree = ast.parse(source)
    except SyntaxError:
        return chunk_by_lines(file_info)  # fallback

    lines = source.splitlines()

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            start = node.lineno - 1
            end = node.end_lineno

            chunk_lines = lines[start:end]
            chunk_text = "\n".join(chunk_lines)

            if len(chunk_text.strip()) < 30:
                continue

            chunk_type = "class" if isinstance(node, ast.ClassDef) else "function"

            chunks.append({
                "content": chunk_text,
                "file": filepath,
                "name": node.name,
                "type": chunk_type,
                "start_line": node.lineno,
                "end_line": node.end_lineno,
                "language": "python",
            })

    # If no chunks found, fall back to line-based
    if not chunks:
        return chunk_by_lines(file_info)

    return chunks


# ─────────────────────────────────────────────
# JavaScript / TypeScript regex-based chunking
# ─────────────────────────────────────────────

JS_PATTERNS = [
    # Arrow functions: const foo = () => {}
    r"((?:export\s+)?(?:const|let|var)\s+\w+\s*=\s*(?:async\s*)?\(.*?\)\s*(?::\s*\w+)?\s*=>)",
    # Regular functions: function foo() {}
    r"((?:export\s+)?(?:async\s+)?function\s+\w+\s*\()",
    # Classes: class Foo {}
    r"((?:export\s+)?class\s+\w+)",
    # React components: export default function / export const
    r"(export\s+default\s+(?:function|class)\s+\w*)",
]

COMBINED_JS = re.compile("|".join(JS_PATTERNS), re.MULTILINE)


def chunk_js(file_info: dict) -> list[dict]:
    """Chunk JS/TS files using regex patterns."""
    chunks = []
    source = file_info["content"]
    filepath = file_info["path"]
    lines = source.splitlines()

    matches = list(COMBINED_JS.finditer(source))

    for i, match in enumerate(matches):
        start_char = match.start()
        end_char = matches[i + 1].start() if i + 1 < len(matches) else len(source)

        chunk_text = source[start_char:end_char].strip()

        if len(chunk_text) < 30:
            continue

        # Truncate huge chunks
        if len(chunk_text) > 3000:
            chunk_text = chunk_text[:3000] + "\n// ... truncated"

        start_line = source[:start_char].count("\n") + 1

        chunks.append({
            "content": chunk_text,
            "file": filepath,
            "name": extract_js_name(match.group()),
            "type": "function/class",
            "start_line": start_line,
            "end_line": start_line + chunk_text.count("\n"),
            "language": file_info["language"],
        })

    if not chunks:
        return chunk_by_lines(file_info)

    return chunks


def extract_js_name(signature: str) -> str:
    """Extract the function/class name from a JS signature."""
    match = re.search(r"(?:function|class|const|let|var)\s+(\w+)", signature)
    return match.group(1) if match else "anonymous"


# ─────────────────────────────────────────────
# Java regex-based chunking
# ─────────────────────────────────────────────

JAVA_PATTERN = re.compile(
    r"((?:public|private|protected|static|final|abstract|synchronized)\s+)"
    r"(?:[\w<>\[\]]+\s+)+"  # return type
    r"(\w+)\s*\(",           # method name
    re.MULTILINE
)

JAVA_CLASS_PATTERN = re.compile(
    r"((?:public|private|protected|abstract|final)?\s*class\s+\w+)",
    re.MULTILINE
)


def chunk_java(file_info: dict) -> list[dict]:
    """Chunk Java files using regex."""
    chunks = []
    source = file_info["content"]
    filepath = file_info["path"]

    all_matches = sorted(
        list(JAVA_PATTERN.finditer(source)) + list(JAVA_CLASS_PATTERN.finditer(source)),
        key=lambda m: m.start()
    )

    for i, match in enumerate(all_matches):
        start_char = match.start()
        end_char = all_matches[i + 1].start() if i + 1 < len(all_matches) else len(source)

        chunk_text = source[start_char:end_char].strip()

        if len(chunk_text) < 30:
            continue
        if len(chunk_text) > 3000:
            chunk_text = chunk_text[:3000] + "\n// ... truncated"

        start_line = source[:start_char].count("\n") + 1
        name_match = re.search(r"\b(\w+)\s*[\({]", match.group())
        name = name_match.group(1) if name_match else "unknown"

        chunks.append({
            "content": chunk_text,
            "file": filepath,
            "name": name,
            "type": "method/class",
            "start_line": start_line,
            "end_line": start_line + chunk_text.count("\n"),
            "language": "java",
        })

    if not chunks:
        return chunk_by_lines(file_info)

    return chunks


# ─────────────────────────────────────────────
# Fallback: line-based chunking
# ─────────────────────────────────────────────

def chunk_by_lines(file_info: dict, chunk_size: int = 50) -> list[dict]:
    """Fallback: split file into chunks of N lines."""
    lines = file_info["content"].splitlines()
    chunks = []

    for i in range(0, len(lines), chunk_size):
        chunk_lines = lines[i:i + chunk_size]
        chunk_text = "\n".join(chunk_lines).strip()

        if chunk_text:
            chunks.append({
                "content": chunk_text,
                "file": file_info["path"],
                "name": f"chunk_{i // chunk_size}",
                "type": "lines",
                "start_line": i + 1,
                "end_line": i + len(chunk_lines),
                "language": file_info.get("language", "unknown"),
            })

    return chunks


# ─────────────────────────────────────────────
# Main dispatcher
# ─────────────────────────────────────────────

def chunk_file(file_info: dict) -> list[dict]:
    """Route file to appropriate chunker based on language."""
    lang = file_info.get("language", "unknown")

    if lang == "python":
        return chunk_python(file_info)
    elif lang in ("javascript", "typescript"):
        return chunk_js(file_info)
    elif lang == "java":
        return chunk_java(file_info)
    else:
        return chunk_by_lines(file_info)


def chunk_all_files(files: list[dict]) -> list[dict]:
    """Chunk all files and return flat list of chunks."""
    all_chunks = []

    for file_info in files:
        chunks = chunk_file(file_info)
        all_chunks.extend(chunks)

    print(f"🔪 Created {len(all_chunks)} chunks from {len(files)} files")
    return all_chunks
