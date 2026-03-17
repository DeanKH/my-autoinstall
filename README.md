# ubuntu-ai

Ubuntu の `autoinstall` 用に `files/` 配下の設定ファイルを HTTP で配信する小さなファイルサーバーです。

## セットアップ

```powershell
uv sync
```

## 起動

```powershell
uv run python main.py
```

デフォルトでは `0.0.0.0:3000` で待ち受け、以下を配信します。

- `http://<ホストIP>:3000/autoinstall.yaml`
- `http://<ホストIP>:3000/dean-autoinstall.yaml`

## オプション

```powershell
uv run python main.py --host 0.0.0.0 --port 8080
```

- `--files-dir`: 配信するディレクトリ
- `--autoinstall-file`: `/autoinstall.yaml` に割り当てるファイル名

## Ubuntu autoinstall での利用例

`nocloud-net` の `user-data` として使う場合の例:

```text
ds=nocloud-net;s=http://<ホストIP>:3000/
```

このサーバーは `files/dean-autoinstall.yaml` を `/autoinstall.yaml` としても公開します。
