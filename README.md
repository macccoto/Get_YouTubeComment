# YouTube Live Chat Downloader (Tkinter)

YouTubeライブ配信URLを入力し、公開ライブ配信のチャットコメントをCSV/JSONへ保存するローカルデスクトップアプリです。  
**YouTube公式API（YouTube Data API v3）のみ**を利用しています。

## セットアップ手順

1. Python 3.11 をインストール
2. 依存関係をインストール

```bash
pip install -r requirements.txt
```

## Google Cloud / YouTube APIキー設定方法

1. [Google Cloud Console](https://console.cloud.google.com/) にログイン
2. プロジェクトを作成（または選択）
3. 「APIとサービス」→「ライブラリ」で **YouTube Data API v3** を有効化
4. 「認証情報」→「認証情報を作成」→「APIキー」
5. 発行されたAPIキーを控える（必要に応じて利用制限を設定）

## .env 設定方法

1. `.env.example` をコピーして `.env` を作成
2. `YOUTUBE_API_KEY` にキーを設定

```env
YOUTUBE_API_KEY=your_api_key_here
```

`.env` を使わず、環境変数 `YOUTUBE_API_KEY` でも設定可能です。

## 起動方法

```bash
python -m src.main
```

## 使い方

1. YouTubeライブ配信URLを入力
2. 保存先を選択
3. 保存形式（CSV/JSON）を選択
4. 「開始」を押す
5. 必要なタイミングで「停止」を押す

## 対応範囲

- 公開中のライブ配信のみ
- `videos.list` で `activeLiveChatId` を取得
- `liveChatMessages.list` でコメントを定期取得
- `nextPageToken` と `pollingIntervalMillis` に基づく継続取得
- 停止ボタンによる安全停止
- 重複 `message_id` の二重保存防止

## 制限事項

- 配信終了後のチャットリプレイ取得は未対応
- メンバー限定配信や権限制約のある配信は取得できない場合あり
- クォータ制限に到達すると取得停止
- JSON保存は停止時にまとめてファイルへ書き出し

## 保存項目

- `message_id`
- `published_at`
- `author_channel_id`
- `author_display_name`
- `message_text`
- `message_type`
- `super_chat_amount`
- `raw_json`

## よくあるエラーと対処

- **APIキーが未設定です**
  - `.env` または環境変数 `YOUTUBE_API_KEY` を設定してください
- **配信中ではない、またはライブチャット取得不可です**
  - URL先が現在ライブ配信中か確認してください
  - ライブチャットが無効化されている可能性があります
- **クォータ制限に達しました**
  - 日次クォータの回復を待つか、利用量を調整してください
- **ネットワークエラー**
  - 回線状態やプロキシ設定を確認してください

## テスト実行

```bash
pytest -q
```
