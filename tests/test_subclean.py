import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from subclean import clean, parse, render

SAMPLE = """1
00:00:01,000 --> 00:00:03,000
<i>Hello</i>   world

2
00:00:02,500 --> 00:00:04,000
Overlapping cue

3
00:00:05,000 --> 00:00:06,000
Same line

4
00:00:06,200 --> 00:00:07,000
Same line
"""


def test_parse_srt_and_clean_basics():
    cues = clean(parse(SAMPLE))

    assert len(cues) == 3
    assert cues[0].text == "Hello world"
    assert cues[0].end <= cues[1].start
    assert cues[2].start == 5.0
    assert cues[2].end == 7.0


def test_parse_webvtt_and_convert_to_srt():
    vtt = """WEBVTT

00:00:01.000 --> 00:00:02.500
First line

00:00:03.000 --> 00:00:04.000
Second line
"""
    cues = clean(parse(vtt))
    srt = render(cues, "srt")

    assert len(cues) == 2
    assert "00:00:01,000 --> 00:00:02,500" in srt
    assert "First line" in srt


def test_convert_to_webvtt_and_text():
    cues = clean(parse(SAMPLE))

    assert render(cues, "vtt").startswith("WEBVTT")
    assert "00:00:01.000 -->" in render(cues, "vtt")
    assert render(cues, "txt").splitlines()[0] == "Hello world"


def test_keep_tags_and_duplicates_options():
    cues = clean(parse(SAMPLE), strip_tags=False, dedupe=False)

    assert len(cues) == 4
    assert "<i>Hello</i> world" == cues[0].text
    assert cues[2].text == cues[3].text == "Same line"


def test_ass_tags_and_empty_lines_are_removed():
    source = """1
00:00:01,000 --> 00:00:02,000
{\\an8}Top line

2
00:00:03,000 --> 00:00:04,000
<i></i>
"""
    cues = clean(parse(source))

    assert len(cues) == 1
    assert cues[0].text == "Top line"


def test_cli_processes_one_file():
    script = Path(__file__).resolve().parents[1] / "subclean.py"

    with tempfile.TemporaryDirectory() as directory:
        source = Path(directory) / "input.srt"
        destination = Path(directory) / "output.vtt"
        source.write_text(SAMPLE, encoding="utf-8")

        result = subprocess.run(
            [
                sys.executable,
                str(script),
                str(source),
                "-o",
                str(destination),
                "--format",
                "vtt",
            ],
            check=True,
            capture_output=True,
            text=True,
        )

        assert "3 cues" in result.stdout
        assert destination.read_text(encoding="utf-8").startswith("WEBVTT")


if __name__ == "__main__":
    tests = [
        value
        for name, value in sorted(globals().items())
        if name.startswith("test_") and callable(value)
    ]
    for test in tests:
        test()
        print(f"PASS {test.__name__}")
    print(f"{len(tests)} tests passed")
