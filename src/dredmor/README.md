# ダンジョンズ・オブ・ドレッドモア 日本語化 winmm.dll のソース

Steam 版 Dungeons of Dredmor（1.1.4）の文字表示を日本語にする `winmm.dll` と、その組み立てに使う道具です。

- `src/` … winmm.dll 本体（C）。Visual Studio 2022 の x86 ツールで `src\build.bat` を実行すると `build\release\winmm.dll` ができます。`src\build.bat test` は試験用の版（`build\test\winmm.dll`、配布しません）を作ります。
- `tools/` … Python の道具。`extract.py` と `exe_strings.py` / `exe_units.py` で原作の文章を集め、`make_images.py` で UI の画像を日本語にし、`sh tools/rebuild.sh release`（merge → make_font → make_data → build.bat）でまとめて組み立てます。`tio.py` は試験用の版を起動・操作する道具です。

必要なもの: Python 3（Pillow、fontTools、numpy、OpenCV、capstone、pefile）、Noto Serif JP と Noto Sans JP、訳の表（このリポジトリには入っていません）。
原作のファイル（exe、XML、画像など）は各自で用意してください。
