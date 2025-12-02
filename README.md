# 駐車場データスクレイピングツール

駐車場管理システムからCSVデータを自動ダウンロードするスクレイピングツールです。

## 機能

- 自動ログイン
- 利用規約同意処理
- 駐車場の全選択
- 検索条件設定（直近7日、精算種別）
- CSVダウンロード
- Shift-JIS → UTF-8 自動変換

## 必要条件

- Python 3.9以上
- Google Chrome（最新版推奨）

## セットアップ

### Windows

```powershell
# 1. プロジェクトディレクトリに移動（配置場所は任意）
cd parking-data-scraper

# 2. 仮想環境の作成
python -m venv venv

# 3. 仮想環境の有効化
venv\Scripts\activate

# 4. 依存ライブラリのインストール
pip install -r requirements.txt

# 5. 環境変数の設定
# .env.example をコピーして .env を作成し、認証情報を設定
copy .env.example .env
# .env ファイルを編集して認証情報を入力
```

### Linux / macOS （ラズパイもここ）

```bash
# 1. プロジェクトディレクトリに移動
cd parking-data-scraper

# 2. 仮想環境の作成
python3 -m venv venv

# 3. 仮想環境の有効化
source venv/bin/activate

# 4. 依存ライブラリのインストール
pip install -r requirements.txt

# 5. 環境変数の設定
# .env.example をコピーして .env を作成し、認証情報を設定
cp .env.example .env
# .env ファイルを編集して認証情報を入力
```

## 環境変数の設定

`.env` ファイルに以下の情報を設定してください：

```
SITE_URL=https://example.com/admin/users/login
COMPANY_CODE=あなたの会社コード
USER_ID=あなたのユーザーID
PASSWORD=あなたのパスワード
DOWNLOAD_DIR=./data
```

| 変数名 | 説明 |
|--------|------|
| SITE_URL | ログインページのURL |
| COMPANY_CODE | 会社コード |
| USER_ID | ログインID |
| PASSWORD | パスワード |
| DOWNLOAD_DIR | CSVの保存先ディレクトリ（相対パス可） |

## 使い方

### ヘッドレスモード（バックグラウンド実行）

```bash
python scraper.py
```

ブラウザを表示せずにバックグラウンドで実行します。定期実行の場合はこっち

### UIモード（ブラウザ表示）

```bash
python scraper.py --ui
```

ブラウザを表示して実行します。動きが見えるのでデバッグや動作確認に適しています。

## 出力

- CSVファイルは `DOWNLOAD_DIR` で指定したディレクトリに保存されます
- ファイル名: `データ一覧_全データ_YYYYMMDDHHMMSS.csv`
- エンコーディング: UTF-8

## 検索条件

以下の検索条件が固定で設定されています：

- **精算日**: 直近7日
- **精算種別**:
  - 不正出庫
  - 緊急脱出
  - 強制出庫
  - 不正出庫精算済

## 注意事項

- 初回実行時はChromeDriverが自動ダウンロードされるため、少し時間がかかります
- ヘッドレスモードで問題が発生する場合は、UIモードで動作確認してください
- サーバーへの負荷を考慮し、過度な頻度での実行は避けてください

## トラブルシューティング

### ChromeDriverのエラー

```bash
# キャッシュをクリアして再実行
rm -rf ~/.wdm  # Linux/macOS
rmdir /s /q %USERPROFILE%\.wdm  # Windows
```
