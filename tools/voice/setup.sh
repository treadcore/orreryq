#!/bin/sh
# make voice -- set up orrery's narrator on this Mac, once (docs/film-directive.md, "The voice"):
#   espeak-ng and ffmpeg (Homebrew), uv, the narrator's own Python (tools/voice/uv.lock), the models at their
#   pinned revisions (about 650 MB, in ~/.cache/huggingface; the Python is 1.4 GB more), and a test that every engine speaks.
# Run it again at any time: what is there is kept. tools/voice/run check says whether it is ready.
set -e
DIR=$(cd "$(dirname "$0")" && pwd)
if [ "$(uname -s)" != Darwin ] || [ "$(uname -m)" != arm64 ]; then
	echo "voice: the narrator runs on an Apple-silicon Mac (MLX, on its GPU); this is $(uname -sm)" >&2
	exit 2
fi
command -v brew >/dev/null || { echo "voice: Homebrew is needed first: https://brew.sh" >&2; exit 2; }
for f in espeak-ng ffmpeg uv; do
	if brew list --versions "$f" >/dev/null 2>&1 || command -v "$f" >/dev/null; then
		echo "voice: $f is here"
	else
		echo "voice: installing $f"
		brew install "$f"
	fi
done
UV=$(command -v uv || echo /opt/homebrew/bin/uv)
echo "voice: the narrator's Python (uv sync --frozen)"
"$UV" sync --quiet --frozen --project "$DIR"
echo "voice: the models, at their pinned revisions"
"$DIR/run" fetch
echo "voice: every engine speaks"
"$DIR/run" test
"$DIR/run" check
