# Ubisoft Division 2 Profile Checker
Ubisoftのユーザー名（`nameOnPlatform`）から公式APIを利用してユーザー情報を取得し、当該ユーザーのTom Clancy's The Division 2向けのstatscard情報をJSONファイルとして保存します。

## 用途
某Discordサーバーにてマッチングの都合上UbisoftアカウントのID入力を求めることが多く、そのIDの正当性を確認するためにDiscord botにこのスクリプトを組み込んでいます。
ゲームを所持していなければstatscard情報が返ってこないため、情報を取得できれば正当なアカウントとしてみなす運用をしています。
実績としてbotアカウント・釣りアカウントの侵入を防げています。

## このリポジトリについて

このリポジトリは、実運用中のDiscord botに組み込んでいる機能のうち、Ubisoftアカウント確認に関する処理だけを切り出したポートフォリオ用の公開リポジトリです。

元のDiscord botには、botトークン、サーバー固有の設定、利用者情報、運用ログなど公開できない情報が含まれるため、完全なbot本体や開発履歴は公開していません。その代わり、本リポジトリでは外部に公開可能な範囲に限定し、API連携・認証情報の外部設定化・レスポンス保存処理など、実際に稼働している機能の中核部分を確認できる形に整理しています。

そのため、このリポジトリ単体ではDiscord botとしては動作しません。Discord bot側から呼び出される補助モジュールの一部として利用される想定です。

### 機能概要
- **ユーザー情報取得**: Ubisoft APIからユーザー情報を取得
- **userId抽出**: 取得したプロフィール情報から`userId`を抽出
- **The Division 2 statscard取得**: 抽出した`userId`を使ってThe Division 2のstatscard情報を取得
- **レスポンス保存**: プロフィール情報とstatscard情報を`log/`配下にJSONファイルとして保存
- **エラーハンドリング**: API通信エラーやユーザーが見つからない場合にメッセージを表示

### 必要なもの
- Python 3.11 以上
- Ubisoft APIアクセス用の認証情報（`ubi_config.json`で設定）
  - メールアドレス、パスワード、`ubiAuthAppId`、`ubiAppId`の値（後述）

### 必要なパッケージ
```bash
pip install requests
```
- **requests**: Ubisoft APIとのHTTP通信に使用

### セットアップと実行方法

1. **依存パッケージをインストール**:
   ```bash
   pip install requests
   ```

2. **設定ファイルを作成**:
   ```bash
   cp ubi_config.json.template ubi_config.json
   ```
   `ubi_config.json`を編集して以下の情報を設定してください：
   ```json
   {
     "email": "your_ubisoft_email@example.com",
     "password": "your_ubisoft_password",
     "ubiAuthAppId": "f68a4bb5-608a-4ff2-8123-be8ef797e0a6",
     "ubiAppId": "your_ubisoft_app_id"
   }
   ```

   - `ubiAuthAppId`: 固定値です。通常は変更しないでください。
   - `ubiAppId`: 公式のログインページ `ubisoft.com/ja-jp` にアクセスしたのち、右上のアイコンをクリックしてログインウィンドウを開きます。URLが `https://connect.ubisoft.com/login?appId=xxxxxxxxxx...` のようになるため、`appId=` 以降の値をコピーしてください。

   なお、認証情報は以下の環境変数からも指定できます。環境変数が不足している場合は`ubi_config.json`の値が利用されます。

   - `email`
   - `password`
   - `ubiAuthAppId`
   - `ubiAppId`

3. **スクリプトを実行**:
   ```bash
   python division2_profile_checker.py <nameOnPlatform>
   ```

   例：
   ```bash
   python division2_profile_checker.py ExampleUser
   ```

### 出力されるファイル

実行に成功すると、`log/`配下に以下のJSONファイルが保存されます。
`log/`ディレクトリが存在しない場合は、スクリプトが自動で作成します。

- `YYYYMMDDHHMM_<nameOnPlatform>_id.json`
  - Ubisoftプロフィール検索APIのレスポンス
  - `profiles`配列に`userId`などが含まれます
- `YYYYMMDDHHMM_<nameOnPlatform>_stats.json`
  - The Division 2のstatscard APIのレスポンス

スクリプト実行中には、抽出した`userId`が以下の形式で標準出力に表示されます。

```text
Extracted userId: <<xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx>>
```

### セキュリティについて

**注意事項**

- `ubi_config.json` にはUbisoftアカウントの認証情報が含まれるため、**絶対にGitリポジトリにコミットしないでください**
- `.gitignore`に以下のエントリを追加することを推奨：
  ```
  ubi_config.json
  .venv
  __pycache__/
  ```
- 認証情報は環境変数での管理を優先的に検討してください

### エラーハンドリング

スクリプトは主に以下の状況でメッセージを表示します：

- **引数が不足している場合**: 実行方法を表示して終了します
- **設定値が不足している場合**: 不足しているキー名を表示して終了します
- **認証チケットが取得できない場合**: `No ticket found in response` を表示します
- **ユーザーが見つからない場合**: `No profiles found in response` を表示します
- **API通信エラーの場合**: HTTPステータスコードやレスポンス本文を表示して終了します

## 現在の完成範囲

このリポジトリは、The Division 2向けのUbisoftアカウント確認機能に用途を限定した完成形です。今後、対応ゲームを増やす予定はないため、汎用的なUbisoft APIクライアントではなく、実運用で必要な範囲に絞った小さな補助モジュールとして整理しています。