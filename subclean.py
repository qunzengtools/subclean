#!/usr/bin/env python3
"""SubClean - offline SRT/VTT subtitle cleanup (Python standard library only).

The open-source edition covers the everyday cleanup jobs: parsing and
converting SRT/WebVTT, fixing overlapping cues, merging consecutive
duplicates, and stripping styling tags. It makes no network requests and
has no third-party dependencies.

Advanced production features (CJK display-width wrapping, movie-style
punctuation, batch processing, JSON quality reports, and time shifting)
are part of SubClean Pro. See README.md for an honest comparison.
"""

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

TIME_RE = re.compile(
    r"(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})\s*-->\s*"
    r"(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})"
)
TAG_RE = re.compile(r"<[^>]+>|\{\\[^}]*\}")


@dataclass
class Cue:
    """One subtitle cue."""

    start: float
    end: float
    lines: list = field(default_factory=list)

    @property
    def text(self):
        return "\n".join(self.lines)

    @property
    def duration(self):
        return max(0.0, self.end - self.start)


def _timestamp(hours, minutes, seconds, milliseconds):
    return (
        int(hours) * 3600
        + int(minutes) * 60
        + int(seconds)
        + int(milliseconds.ljust(3, "0")) / 1000.0
    )


def parse(text):
    """Parse SRT or WebVTT content into a list of Cue objects."""
    text = text.replace("\r\n", "\n").replace("\r", "\n").lstrip("\ufeff")
    cues = []

    for block in re.split(r"\n\s*\n", text):
        lines = [
            line.rstrip()
            for line in block.strip("\n").split("\n")
            if line.strip() != ""
        ]
        if not lines:
            continue
        if lines[0].strip().upper().startswith(("WEBVTT", "NOTE", "STYLE", "REGION")):
            if not any("-->" in line for line in lines):
                continue

        timing_index = next(
            (index for index, line in enumerate(lines) if "-->" in line), None
        )
        if timing_index is None:
            continue

        match = TIME_RE.search(lines[timing_index])
        if not match:
            continue

        start = _timestamp(*match.groups()[:4])
        end = _timestamp(*match.groups()[4:])
        body = lines[timing_index + 1 :]
        if body:
            cues.append(Cue(start, end, body))

    return cues


def format_time(seconds, vtt=False):
    """Format seconds as an SRT or WebVTT timestamp."""
    seconds = max(0.0, seconds)
    hours = int(seconds // 3600)
    minutes = int(seconds % 3600 // 60)
    whole_seconds = int(seconds % 60)
    milliseconds = int(round((seconds - int(seconds)) * 1000))
    if milliseconds == 1000:
        whole_seconds += 1
        milliseconds = 0
    separator = "." if vtt else ","
    return f"{hours:02d}:{minutes:02d}:{whole_seconds:02d}{separator}{milliseconds:03d}"


def render(cues, fmt="srt"):
    """Render cues as SRT, WebVTT, or plain text."""
    if fmt not in {"srt", "vtt", "txt"}:
        raise ValueError(f"unsupported format: {fmt}")

    output = []
    if fmt == "vtt":
        output.append("WEBVTT\n")

    for index, cue in enumerate(cues, 1):
        if fmt == "txt":
            output.append(cue.text)
            continue
        if fmt == "srt":
            output.append(str(index))
        output.append(
            f"{format_time(cue.start, fmt == 'vtt')} --> "
            f"{format_time(cue.end, fmt == 'vtt')}"
        )
        output.append(cue.text)
        output.append("")

    return "\n".join(output).strip() + "\n"


def clean(cues, min_gap=0.04, strip_tags=True, dedupe=True):
    """Clean cues without changing their wording or line breaks.

    - Optionally remove HTML and ASS styling tags.
    - Collapse repeated whitespace and drop empty lines/cues.
    - Merge an identical cue that follows within one second.
    - Shorten an earlier cue when it overlaps the next cue, leaving
      ``min_gap`` seconds between them where possible.
    """
    result = []

    for cue in cues:
        lines = []
        for line in cue.lines:
            if strip_tags:
                line = TAG_RE.sub("", line)
            line = re.sub(r"\s+", " ", line).strip()
            if line:
                lines.append(line)
        if not lines:
            continue

        start = max(0.0, cue.start)
        end = max(start + 0.1, cue.end)
        new_cue = Cue(start, end, lines)

        if (
            dedupe
            and result
            and result[-1].text == new_cue.text
            and new_cue.start - result[-1].end < 1.0
        ):
            result[-1].end = max(result[-1].end, new_cue.end)
            continue

        if result and new_cue.start < result[-1].end + min_gap:
            result[-1].end = max(
                result[-1].start + 0.1,
                new_cue.start - min_gap,
            )
        result.append(new_cue)

    return result


def process_file(source, destination, fmt="srt", **clean_options):
    """Clean one subtitle file and return the number of output cues."""
    source_text = Path(source).read_text(encoding="utf-8-sig", errors="replace")
    cues = clean(parse(source_text), **clean_options)
    Path(destination).write_text(render(cues, fmt), encoding="utf-8")
    return len(cues)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="subclean",
        description="Clean and convert one SRT/VTT subtitle file offline.",
    )
    parser.add_argument("input", help="Input .srt or .vtt file")
    parser.add_argument("-o", "--output", help="Output file")
    parser.add_argument(
        "--format",
        choices=["srt", "vtt", "txt"],
        default="srt",
        help="Output format (default: srt)",
    )
    parser.add_argument(
        "--min-gap",
        type=float,
        default=0.04,
        help="Minimum gap between cues in seconds (default: 0.04)",
    )
    parser.add_argument(
        "--keep-tags",
        action="store_true",
        help="Keep HTML/ASS styling tags instead of stripping them",
    )
    parser.add_argument(
        "--keep-duplicates",
        action="store_true",
        help="Do not merge consecutive duplicate cues",
    )
    args = parser.parse_args(argv)

    if args.min_gap < 0:
        parser.error("--min-gap must be zero or greater")

    source = Path(args.input)
    if not source.is_file():
        parser.error(f"input not found: {source}")

    if args.output:
        destination = Path(args.output)
    elif args.format != source.suffix[1:].lower():
        destination = source.with_suffix("." + args.format)
    else:
        destination = source.with_name(source.stem + ".clean" + source.suffix)

    cue_count = process_file(
        source,
        destination,
        args.format,
        min_gap=args.min_gap,
        strip_tags=not args.keep_tags,
        dedupe=not args.keep_duplicates,
    )
    print(f"Wrote {destination} ({cue_count} cues)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
