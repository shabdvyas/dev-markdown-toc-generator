# Markdown Table of Contents Generator
# Parse headings, build GitHub anchors, skip fenced code blocks.
import re
from collections import Counter

HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")

def slugify(title):
    slug = title.strip().lower()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"[\s_]+", "-", slug)
    return re.sub(r"-+", "-", slug).strip("-")

def parse_headings(markdown):
    headings, in_fence = [], False
    for line_no, line in enumerate(markdown.splitlines(), 1):
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = HEADING_RE.match(line)
        if match:
            level = len(match.group(1))
            title = re.sub(r"[*_`]", "", match.group(2)).strip()
            headings.append({"level": level, "title": title, "line": line_no})
    return headings

def assign_anchors(headings):
    seen = Counter()
    for heading in headings:
        base = slugify(heading["title"]) or "section"
        count = seen[base]
        seen[base] += 1
        heading["anchor"] = base if count == 0 else f"{base}-{count}"
    return headings

def build_toc(markdown, min_level=1, max_level=3, numbered=False):
    headings = assign_anchors(parse_headings(markdown))
    selected = [h for h in headings if min_level <= h["level"] <= max_level]
    if not selected:
        return []
    base = min(h["level"] for h in selected)
    lines = []
    counters = Counter()
    for heading in selected:
        depth = heading["level"] - base
        indent = "  " * depth
        if numbered:
            counters[depth] += 1
            for deeper in list(counters):
                if deeper > depth:
                    counters[deeper] = 0
            prefix = ".".join(str(counters[d]) for d in range(depth + 1)) + ". "
        else:
            prefix = "- "
        lines.append(f"{indent}{prefix}[{heading['title']}](#{heading['anchor']})")
    return lines

def statistics(markdown):
    headings = parse_headings(markdown)
    levels = Counter(h["level"] for h in headings)
    duplicates = [t for t, c in Counter(h["title"] for h in headings).items() if c > 1]
    return {"headings": len(headings), "by_level": dict(sorted(levels.items())),
            "duplicate_titles": duplicates}

SAMPLE = """# Shin Craft Motion
## Services
### Web Development
### Video Editing
## Pricing & Plans!
## Services
```python
# Not A Heading
```
## FAQ
### How to Order?
"""

def main():
    print("Table of contents:")
    print("\n".join(build_toc(SAMPLE)))
    print("\nNumbered, levels 2-3:")
    print("\n".join(build_toc(SAMPLE, min_level=2, numbered=True)))
    print("\nStatistics:", statistics(SAMPLE))
    print("Slug demo:", slugify("Pricing & Plans! (2026)"))

if __name__ == "__main__":
    main()
