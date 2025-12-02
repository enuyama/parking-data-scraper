"""
駐車場データCSVダウンロード用スクレイピングツール
"""

import os
import sys
import time
import random
import glob
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service

# 環境変数の読み込み
load_dotenv()


class ParkingDataScraper:
    """駐車場データスクレイピングクラス"""

    def __init__(self, headless=True):
        """初期化

        Args:
            headless: True=ヘッドレスモード（バックグラウンド）, False=UIモード（ブラウザ表示）
        """
        self.site_url = os.getenv('SITE_URL')
        self.company_code = os.getenv('COMPANY_CODE')
        self.user_id = os.getenv('USER_ID')
        self.password = os.getenv('PASSWORD')
        self.headless = headless

        # ダウンロードディレクトリ（相対パスを絶対パスに変換）
        download_dir = os.getenv('DOWNLOAD_DIR')
        self.download_dir = os.path.abspath(download_dir)

        self.driver = None
        self.wait = None

    def setup_driver(self):
        """WebDriverの初期化"""
        print("ブラウザを起動中...")

        # Chrome オプションの設定
        chrome_options = webdriver.ChromeOptions()

        # ダウンロード設定
        prefs = {
            "download.default_directory": self.download_dir,
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "safebrowsing.enabled": True
        }
        chrome_options.add_experimental_option("prefs", prefs)

        # ヘッドレスモード設定
        if self.headless:
            chrome_options.add_argument('--headless')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--window-size=1920,1080')
            print("ヘッドレスモードで実行します")
        else:
            print("UIモードで実行します")

        # ChromeDriverの自動セットアップ
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)

        # 待機設定（最大10秒）
        self.wait = WebDriverWait(self.driver, 10)

        print("ブラウザの起動が完了しました")

    def login(self):
        """ログイン処理"""
        try:
            print(f"ログインページにアクセス中: {self.site_url}")
            self.driver.get(self.site_url)

            # ログインフォームの入力
            print("ログイン情報を入力中...")

            # 会社コード入力（name="customer_id"）
            company_code_input = self.wait.until(
                EC.presence_of_element_located((By.NAME, "customer_id"))
            )
            company_code_input.clear()
            company_code_input.send_keys(self.company_code)

            # ログインID入力（name="login"）
            user_id_input = self.driver.find_element(By.NAME, "login")
            user_id_input.clear()
            user_id_input.send_keys(self.user_id)

            # パスワード入力（name="password"）
            password_input = self.driver.find_element(By.NAME, "password")
            password_input.clear()
            password_input.send_keys(self.password)

            # ログインボタンをクリック（type="button"）
            print("ログインボタンをクリック中...")
            login_button = self.driver.find_element(By.CSS_SELECTOR, "button.submit")
            login_button.click()

            # ログイン後の画面遷移を待機
            time.sleep(2)

            # ログイン成功の確認
            current_url = self.driver.current_url
            if "login" not in current_url:
                print(f"ログインに成功しました: {current_url}")
                return True
            else:
                print("ログインに失敗した可能性があります")
                return False

        except TimeoutException:
            print("エラー: ログインページの読み込みがタイムアウトしました")
            return False
        except NoSuchElementException as e:
            print(f"エラー: ログインフォームの要素が見つかりません - {e}")
            return False
        except Exception as e:
            print(f"ログイン中に予期しないエラーが発生しました: {e}")
            return False

    def handle_agreement(self):
        """利用規約同意処理（表示されない場合はスキップ）"""
        try:
            print("利用規約画面を確認中...")

            # 同意ボタンを短いタイムアウトで探す（表示されない場合はスキップ）
            short_wait = WebDriverWait(self.driver, 3)
            agreement_button = short_wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "button.submit"))
            )

            # 3〜9秒のランダムな待機（人間らしい動作）
            wait_time = random.uniform(3, 9)
            print(f"利用規約を確認中... ({wait_time:.1f}秒待機)")
            time.sleep(wait_time)

            # 同意ボタンをクリック
            print("利用規約に同意中...")
            agreement_button.click()

            # 画面遷移を待機
            time.sleep(2)
            print("利用規約に同意しました")
            return True

        except TimeoutException:
            # 同意ボタンが見つからない場合はスキップ（既に同意済みの可能性）
            print("利用規約画面が表示されませんでした。スキップします。")
            return True
        except Exception as e:
            print(f"利用規約同意処理中にエラーが発生しました: {e}")
            return False

    def navigate_to_data_list(self):
        """データ一覧ページへ遷移"""
        try:
            print("データ一覧ページへ遷移中...")

            # データ一覧リンクをクリック
            data_list_link = self.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, 'a[href="/admin/data_refers/index/list"]'))
            )
            data_list_link.click()

            # ページ遷移を待機
            time.sleep(2)

            # 遷移確認
            if "data_refers" in self.driver.current_url:
                print(f"データ一覧ページへ遷移しました: {self.driver.current_url}")
                return True
            else:
                print("データ一覧ページへの遷移に失敗した可能性があります")
                return False

        except TimeoutException:
            print("エラー: データ一覧リンクが見つかりませんでした")
            return False
        except Exception as e:
            print(f"データ一覧ページ遷移中にエラーが発生しました: {e}")
            return False

    def select_parking_lots(self):
        """駐車場を全選択して検索画面へ遷移"""
        try:
            print("駐車場を選択中...")

            # 全選択ボタンをクリック
            all_select_button = self.wait.until(
                EC.element_to_be_clickable((By.ID, "AllSelect"))
            )
            all_select_button.click()
            print("全選択ボタンをクリックしました")

            time.sleep(1)

            # 選択ボタンをクリック（検索画面へ遷移）
            select_button = self.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "a.btn.btn-primary.submit"))
            )
            select_button.click()
            print("選択ボタンをクリックしました")

            # 検索画面への遷移を待機
            time.sleep(2)
            print("検索画面へ遷移しました")
            return True

        except TimeoutException:
            print("エラー: 駐車場選択の要素が見つかりませんでした")
            return False
        except Exception as e:
            print(f"駐車場選択中にエラーが発生しました: {e}")
            return False

    def set_date_range(self):
        """精算日の範囲を設定（直近7日）"""
        try:
            print("精算日を設定中...")

            # 日付入力フィールドをクリックしてドロップダウンを開く
            date_input = self.wait.until(
                EC.element_to_be_clickable((By.ID, "date"))
            )
            date_input.click()
            print("日付フィールドをクリックしました")

            time.sleep(1)

            # 直近7日を選択
            last_7_days = self.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, 'li[data-range-key="直近7日"]'))
            )
            last_7_days.click()
            print("直近7日を選択しました")

            time.sleep(1)
            return True

        except TimeoutException:
            print("エラー: 日付設定の要素が見つかりませんでした")
            return False
        except Exception as e:
            print(f"精算日設定中にエラーが発生しました: {e}")
            return False

    def set_adjustment_types(self):
        """精算種別を設定（チェックボックスにチェック）"""
        try:
            print("精算種別を設定中...")

            # チェックするチェックボックスのIDリスト（ラベルのfor属性に対応）
            checkbox_ids = [
                "AdjustDataKind03",  # 不正出庫
                "AdjustDataKind05",  # 緊急脱出
                "AdjustDataKind13",  # 強制出庫
                "AdjustDataKind14",  # 不正出庫精算済
            ]

            for checkbox_id in checkbox_ids:
                # ラベルをクリックしてチェックボックスをトグル
                label = self.wait.until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, f'label[for="{checkbox_id}"]'))
                )

                # チェックボックスの状態を確認
                checkbox = self.driver.find_element(By.ID, checkbox_id)
                if not checkbox.is_selected():
                    label.click()

            print("精算種別を設定しました（不正出庫、緊急脱出、強制出庫、不正出庫精算済）")
            return True

        except TimeoutException:
            print("エラー: 精算種別チェックボックスが見つかりませんでした")
            return False
        except Exception as e:
            print(f"精算種別設定中にエラーが発生しました: {e}")
            return False

    def execute_search(self):
        """検索を実行"""
        try:
            print("検索を実行中...")

            # 検索ボタンをクリック
            search_button = self.wait.until(
                EC.element_to_be_clickable((By.ID, "BtnSearch"))
            )
            search_button.click()

            # 検索結果の読み込みを待機
            time.sleep(3)
            print("検索が完了しました")
            return True

        except TimeoutException:
            print("エラー: 検索ボタンが見つかりませんでした")
            return False
        except Exception as e:
            print(f"検索実行中にエラーが発生しました: {e}")
            return False

    def download_csv(self):
        """CSVをダウンロード"""
        try:
            print("CSVをダウンロード中...")

            # CSVダウンロードボタンをクリック
            csv_button = self.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, 'a[data-action="/admin/data_refers/index/csv/1"]'))
            )

            # 3〜9秒のランダムな待機（人間らしい動作）
            wait_time = random.uniform(3, 9)
            print(f"ダウンロード準備中... ({wait_time:.1f}秒待機)")
            time.sleep(wait_time)

            csv_button.click()

            # ダウンロード完了を待機
            time.sleep(5)

            # ダウンロードしたCSVをUTF-8に変換
            self._convert_csv_to_utf8()

            print(f"CSVをダウンロードしました。保存先: {self.download_dir}")
            return True

        except TimeoutException:
            print("エラー: CSVダウンロードボタンが見つかりませんでした")
            return False
        except Exception as e:
            print(f"CSVダウンロード中にエラーが発生しました: {e}")
            return False

    def _convert_csv_to_utf8(self):
        """ダウンロードしたCSVファイルをShift-JISからUTF-8に変換"""
        try:
            # ダウンロードディレクトリ内の最新CSVファイルを取得
            csv_files = glob.glob(os.path.join(self.download_dir, "*.csv"))
            if not csv_files:
                print("警告: CSVファイルが見つかりませんでした")
                return

            # 最新のファイルを取得
            latest_csv = max(csv_files, key=os.path.getmtime)

            # Shift-JISで読み込み、UTF-8で保存
            with open(latest_csv, 'r', encoding='shift_jis') as f:
                content = f.read()

            with open(latest_csv, 'w', encoding='utf-8') as f:
                f.write(content)

            print(f"CSVをUTF-8に変換しました: {os.path.basename(latest_csv)}")

        except Exception as e:
            print(f"警告: CSV変換中にエラーが発生しました: {e}")

    def cleanup(self):
        """リソースのクリーンアップ"""
        if self.driver:
            print("ブラウザを終了中...")
            self.driver.quit()
            print("ブラウザを終了しました")


def main():
    """メイン実行関数"""
    # 引数ありでUIモード、引数なしでヘッドレスモード
    headless = len(sys.argv) == 1
    scraper = ParkingDataScraper(headless=headless)

    try:
        # WebDriverの初期化
        scraper.setup_driver()

        # ログイン
        if not scraper.login():
            print("ログインに失敗しました。処理を終了します。")
            return

        # 利用規約同意処理
        if not scraper.handle_agreement():
            print("利用規約同意処理に失敗しました。処理を終了します。")
            return

        # データ一覧ページへ遷移
        if not scraper.navigate_to_data_list():
            print("データ一覧ページへの遷移に失敗しました。処理を終了します。")
            return

        # 駐車場を全選択して検索画面へ遷移
        if not scraper.select_parking_lots():
            print("駐車場選択に失敗しました。処理を終了します。")
            return

        # 精算日を設定（直近7日）
        if not scraper.set_date_range():
            print("精算日設定に失敗しました。処理を終了します。")
            return

        # 精算種別を設定
        if not scraper.set_adjustment_types():
            print("精算種別設定に失敗しました。処理を終了します。")
            return

        # 検索を実行
        if not scraper.execute_search():
            print("検索実行に失敗しました。処理を終了します。")
            return

        # CSVをダウンロード
        if not scraper.download_csv():
            print("CSVダウンロードに失敗しました。処理を終了します。")
            return

        print("CSVダウンロードが完了しました。")

    except Exception as e:
        print(f"エラーが発生しました: {e}")
    finally:
        # クリーンアップ
        scraper.cleanup()


if __name__ == "__main__":
    main()
