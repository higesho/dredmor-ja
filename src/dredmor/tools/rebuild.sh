#!/bin/sh
# 訳をまとめ直して、試験版 DLL を作る（引数 release で配布版）
cd "$(dirname "$0")/.." || exit 1
python tools/merge.py && python tools/make_font.py && python tools/make_data.py || exit 1
if [ "$1" = "release" ]; then cmd //c "src\build.bat" 2>&1 | grep -E "error|BUILD OK"; else cmd //c "src\build.bat test" 2>&1 | grep -E "error|BUILD OK"; fi
