# SubClean

> 中文简介：SubClean 是一个离线运行的 SRT/VTT 字幕清理小工具，用来修复字幕时间重叠、合并连续重复字幕、清除样式标签，并转换 SRT、WebVTT 和纯文本格式。纯 Python 标准库实现，不联网、不上传文件。更多创作者工具与 YouTube 运营文章见 [群增网 qunzeng.com](https://qunzeng.com)。

[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/qunzengtools/subclean?style=social)](https://github.com/qunzengtools/subclean)
[![GitHub issues](https://img.shields.io/github/issues/qunzengtools/subclean)](https://github.com/qunzengtools/subclean/issues)

SubClean is a small, offline command-line tool for cleaning subtitle files
before upload or editing. It fixes common timing and formatting problems in
SRT and WebVTT files without sending unpublished scripts or client material
to an online service.

It is written in original Python code and uses only the standard library.
There are no packages to install, no API keys, and no network requests.

## Features

- Parse SRT and WebVTT subtitle files
- Export cleaned subtitles as SRT, WebVTT, or plain TXT
- Fix overlapping cues and leave a configurable minimum gap
- Merge identical consecutive cues that occur close together
- Strip HTML tags such as `<i>` and ASS tags such as `{\an8}`
- Collapse repeated whitespace and remove empty cues
- Process one file at a time from the command line
- Run completely offline with Python 3.9 or newer

SubClean deliberately does not rewrite wording or rewrap lines in this
open-source edition. Those production-oriented features are in SubClean Pro;
see the comparison below.

## Installation

Clone the repository after it is published:

```bash
git clone https://github.com/qunzengtools/subclean.git
cd subclean
```

No dependency installation is required. Check that Python 3.9 or newer is
available:

```bash
python3 --version
```

On Windows, use `python` instead of `python3` if that is how Python is
installed on your system.

## Usage

Clean an SRT file and choose the output name:

```bash
python3 subclean.py input.srt -o cleaned.srt
```

Convert WebVTT to SRT:

```bash
python3 subclean.py input.vtt -o output.srt --format srt
```

Convert SRT to WebVTT:

```bash
python3 subclean.py input.srt -o output.vtt --format vtt
```

Export only the subtitle text:

```bash
python3 subclean.py input.srt -o transcript.txt --format txt
```

Keep styling tags or duplicate cues when your workflow needs them:

```bash
python3 subclean.py input.srt -o cleaned.srt --keep-tags
python3 subclean.py input.srt -o cleaned.srt --keep-duplicates
```

Set a larger minimum gap between cues:

```bash
python3 subclean.py input.srt -o cleaned.srt --min-gap 0.08
```

### Options

| Option | Meaning |
|---|---|
| `-o, --output FILE` | Output file. If omitted, SubClean chooses a nearby output name. |
| `--format srt\|vtt\|txt` | Output format. Default: `srt`. |
| `--min-gap SECONDS` | Minimum gap left when fixing overlaps. Default: `0.04`. |
| `--keep-tags` | Keep HTML/ASS styling tags instead of stripping them. |
| `--keep-duplicates` | Do not merge consecutive duplicate cues. |
| `-h, --help` | Show command-line help. |

## Example

The repository includes a deliberately messy sample:

```bash
python3 subclean.py examples/sample.srt -o examples/sample.cleaned.srt
```

Input excerpt:

```srt
1
00:00:01,000 --> 00:00:03,500
<i>Welcome back.</i>   Today we clean a messy subtitle file.

2
00:00:03,200 --> 00:00:05,000
This cue overlaps the previous one and needs fixing.
```

Cleaned output excerpt:

```srt
1
00:00:01,000 --> 00:00:03,160
Welcome back. Today we clean a messy subtitle file.

2
00:00:03,200 --> 00:00:05,000
This cue overlaps the previous one and needs fixing.
```

The full input and expected output are in
[`examples/sample.srt`](examples/sample.srt) and
[`examples/sample.cleaned.srt`](examples/sample.cleaned.srt).

## Free vs. Pro

SubClean is the free, open-source basic edition. SubClean Pro is the paid
production edition for creators who process subtitles regularly.

| Capability | SubClean (free) | SubClean Pro |
|---|:---:|:---:|
| Parse SRT and WebVTT | Yes | Yes |
| Export SRT, WebVTT, and TXT | Yes | Yes |
| Fix overlapping cues | Yes | Yes |
| Merge consecutive duplicates | Yes | Yes |
| Strip HTML/ASS styling tags | Yes | Yes |
| CJK display-width line wrapping without splitting ASCII words/model names | No | Yes |
| Movie-style punctuation mode | No | Yes |
| Batch-process a folder | No | Yes |
| JSON quality report (CPS, too-short, and too-long cues) | No | Yes |
| Shift all cues by a time offset | No | Yes |
| License | MIT | Marketplace license |

SubClean Pro is currently awaiting marketplace review. The purchase link
will be added here after the Codester listing is approved; no placeholder
purchase link is provided in the meantime.

## Tests

The tests use only Python's standard library and can be run directly:

```bash
python3 tests/test_subclean.py
```

They also work with pytest if you already use it:

```bash
python3 -m pytest tests/ -q
```

## Limitations

- One input file per command; folder batch processing is a Pro feature.
- Existing line breaks are preserved; long lines are not rewrapped.
- Cue order is preserved. SubClean does not sort a badly disordered file.
- It cleans formatting and timing overlaps, but it does not transcribe,
  translate, proofread, or judge subtitle wording.

## More creator resources

SubClean is maintained by Qunzeng. For Chinese-language articles about
YouTube operations, creator workflows, and practical production tools, visit
[qunzeng.com](https://qunzeng.com).

## License

SubClean is released under the [MIT License](LICENSE).
