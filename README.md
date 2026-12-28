# Imaizumi Lab — GitHub Pages 版

東京大学 今泉研究室の静的ウェブサイトです。日本語・英語の掲載情報を JSON ファイルに分離し、Python の標準ライブラリだけで HTML を生成します。GitHub に更新を反映すると、GitHub Actions が自動で再生成・公開するため、通常の更新ではデザインやサーバーを操作する必要はありません。

## 0. すぐにプレビューする

配布ZIPには生成済みの `_site/` も含まれます。展開後に `_site/index.html` をブラウザで開くと、サーバーなしで全ページを確認できます。別添の単体HTMLプレビューも全16ページを確認できます（プレビューのみ、公開用ではありません）。

## 1. 最初に準備するもの

- GitHub アカウント（できれば研究室で管理する GitHub Organization）
- GitHub Desktop または Git コマンドを使える環境
- 独自ドメイン `imalab.org` の DNS を管理できる権限
- ローカルで事前確認する場合は Python 3

GitHub Free でも公開リポジトリに対して GitHub Pages を利用できます。公開リポジトリのファイル・履歴は誰でも閲覧できるため、個人情報、非公開論文、パスワード、API キー、Zoom のアクセス情報などは入れないでください。複数の管理者を設け、二要素認証を有効にすることを推奨します。

## 2. GitHub にサイトを登録する（現在のサイトはまだ変更しない）

### GitHub Desktop を使う場合（推奨）

1. この配布ファイルを展開し、`README.md` と `data/`、`tools/`、`assets/`、隠しフォルダ `.github/` が同じ階層にあることを確認します。
2. [GitHub Desktop](https://desktop.github.com/) に GitHub アカウントでサインインします。
3. Desktop の **File → Add Local Repository** を選び、展開したサイトフォルダを指定します。まだ Git リポジトリでないと表示された場合は、その場所での新規リポジトリ作成を選びます。別のサブフォルダを作らないよう最終的なフォルダ構成を確かめます。
4. 初回コミットを作成し、**Publish repository** を選びます。Organization を選択できる場合は研究室の Organization を所有者にし、公開リポジトリとして作成します。リポジトリ名は例えば `imalab-website`。
5. GitHub 上で `.github/workflows/` 以下のファイルがアップロードされていること、主ブランチ名が `main` であることを確認します。

ブラウザでファイルを個別にドラッグして登録すると、隠しフォルダやディレクトリ構造を落としやすいため、Desktop または Git を使用してください。

### Git コマンドを使う場合

GitHub 上で、研究室 Organization（または個人アカウント）所有の空の公開リポジトリを作ります。README やライセンスの自動生成は不要です。展開先のフォルダで実行します。

```sh
git init -b main
git add .
git commit -m "Initial lab website"
git remote add origin https://github.com/YOUR-ORG/imalab-website.git
git push -u origin main
```

`YOUR-ORG` とリポジトリ名は実際の情報に置換してください。GitHub の認証は GitHub Desktop や通常の Git 認証手段で行います。トークンをソースや ChatGPT の会話に貼らないでください。

> `_site/` は生成物です。公開用の生成は自動化されており、普段はリポジトリに追加・手動編集する必要はありません。

## 3. GitHub Pages を有効化する

1. リポジトリの **Settings → Pages** を開きます。
2. **Build and deployment → Source** で **GitHub Actions** を選びます。
3. このリポジトリには Pages 用のワークフローが同梱されているので、GitHub が表示する雛形を新たに追加する必要はありません。
4. 初回プッシュ時の実行が Pages を有効にする前で失敗していた場合は、**Actions** タブからワークフローを選び、手動で **Run workflow**（または既存の実行の **Re-run jobs**）を実行します。`main` が対象であることを確認します。
5. ビルドとデプロイが成功したら、Settings → Pages に表示される公開 URL を開きます。

公開 URL は通常、例えば `https://YOUR-ORG.github.io/imalab-website/` です（Organization のサイト用の特別なリポジトリ名を使った場合はパスが異なります）。最初にこの GitHub の標準 URL で、PC・スマホ表示、日英切替、各ページ、外部リンク、掲載内容などを確認してください。

**この段階では今の Wix サイトや DNS を変更しません。** また、標準 URL での公開テストもインターネット上から閲覧できます。掲載内容の公開可否は事前に確認してください。

## 4. 独自ドメインへ安全に切り替える

現サイトの URL は `https://www.imalab.org` です。新しいサイトの確認が済んでから切り替えます。

### 4-1. DNS のバックアップとドメイン所有権の確認

- ドメインの DNS 管理画面で、既存のレコード（名前・種類・値・TTL）を控えます。特に `www` の Wix 向けレコード、ルートドメイン `imalab.org` のレコードを保存します。Wix 側の契約や現在のサイトは、切替を確認するまでは維持してください。
- DNS の管理場所は必ずしもドメイン購入先とは限りません。現在の権威 DNS 管理画面で作業してください。
- GitHub Organization の **Settings → Pages → Add a domain** に進み、`imalab.org` を入力します。個人が所有するリポジトリの場合は個人の **Settings → Pages** から行います。
- GitHub が表示する TXT レコードを DNS に追加し、反映後に GitHub 側で Verify を行います。提示された値をそのまま使い、既存の TXT/MX レコードは削除しないでください。GitHub Pages の所有権確認用 TXT レコードは確認後も保持します。

この TXT レコードの追加だけで既存サイトの向き先は変わりません。

### 4-2. GitHub 側に先に独自ドメインを追加

対象リポジトリの **Settings → Pages → Custom domain** に `www.imalab.org` を入力して保存します。まだ DNS が Wix を指している時点では DNS チェックが未完了になることがあります。それから DNS を変更します。

> GitHub Actions で公開する場合、リポジトリ内の `CNAME` ファイルだけでは独自ドメインは設定されません。必ずリポジトリの Pages 設定を使います。

### 4-3. DNS の向き先を変える

DNS 管理画面で、従来 `www` を Wix に向けていたレコードを、次の CNAME に置き換えます。

| 名前 | 種類 | 値（例） |
| --- | --- | --- |
| www | CNAME | YOUR-ORG.github.io |

`YOUR-ORG` は実際の GitHub Organization またはアカウント名に置き換えます。プロジェクトのリポジトリ名や `https://`、URL のパスは値に含めません。既存の `www` の A/AAAA/CNAME レコードと衝突しないようにし、同名のレコードだけを必要に応じて変更します。DNS プロバイダによっては名前欄に完全修飾名を入れる必要があります。

`imalab.org` の www なしのURLも新サイトに転送したい場合は、GitHub 公式の「apex domain」設定に従い、ルートドメインに ALIAS/ANAME または所定の A レコードを設定します。詳細と IP は [公式手順](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site) の最新値を参照してください。www なしをどう運用するか不明な間は、ルート側を不用意に変更しません。

**ネームサーバー、MX、既存のメール認証用 TXT（SPF/DKIM/DMARC）、その他のサブドメインのレコードは触らず、ワイルドカード DNS は使わないでください。** 既存のメールサービスを壊さないためです。

### 4-4. HTTPS と公開の確認

DNS の反映には時間がかかることがあります。Pages の DNS チェックが通り、証明書が発行されたら **Enforce HTTPS** を有効にします。

- `https://www.imalab.org` をシークレットウィンドウや別の回線から確認します。
- 必要に応じて www なしから期待どおり転送されるか確認します。
- トップページだけでなく、Research、People、Publications、Lecture 等のページ・外部リンクも確認します。
- 旧サイトにアクセスしていた検索エンジンやリンク元からの動線も確認し、問題がなければしばらく様子を見た後に旧 Wix サイトの停止・契約変更を検討します。

### 切替で問題が起きた場合

1. DNS を事前に記録した Wix 側の値へ戻します（www、apex を変更した場合は apex も）。DNS 反映後に旧サイトが再表示されることを確かめます。
2. GitHub Pages の Custom domain 設定を必要に応じて外します。GitHub を指す DNS が残っていないことを確認してから行います。
3. 旧サイトと GitHub の標準 URL を使い分けながら原因を調べます。DNS の反映には時間がかかる場合があります。

ページの内容だけを以前の版に戻したい場合は、ドメイン設定を変える必要はありません。GitHub のコミット履歴から、問題のある変更を取り消すコミット（revert）を作って `main` に反映します。

## 5. 日常の更新（公開作業を自動化）

日々の更新は `data/` の JSON を編集するだけです。例えば、以下のファイルで情報を分離しています。

| ファイル | 更新対象 |
| --- | --- |
| `data/lab.json` | 研究室基本情報・メンバー・学生募集・連絡先 |
| `data/research.json` | トップページの研究領域、研究紹介の本文・代表論文 |
| `data/activity.json` | 研究室活動、学位論文、受賞など |
| `data/lecture.json` | 講義・案内 |
| `data/publications.json` | 今泉允聡が著者に含まれる英語の採択・出版論文 |

### ChatGPT / Codex から更新する

GitHub リポジトリを ChatGPT/Codex で扱える環境へ接続し、対象リポジトリを指定して依頼します。接続が利用できない場合は、対象 JSON ファイルを ChatGPT に渡し、変更済みファイルを受け取って GitHub に反映するだけでも運用できます。`AGENTS.md` に沿って構造を保ちます。例えば：

- 「現メンバーの一覧に○○さんを追加してください。日英両方を更新し、変更点を説明してください」
- 「この DOI/arXiv URL の書誌情報を確認して論文一覧に追加。重複を確認してください」
- 「学位論文一覧に今年の修了者2名を追記し、既存のデザインは変えないでください」

GitHub 上でもファイルを直接開いて編集できます。変更を確認してコミットを `main` に反映すると、GitHub Actions がビルド・デプロイを自動実行します。複数人で更新するときは Pull Request を作って確認してからマージする運用が安全です。

## 6. ローカルで確認したい場合

サイトのルート（この README がある場所）で次を実行します。

```sh
python3 tools/build.py
python3 tools/check.py
python3 -m http.server 8000 -d _site
```

ブラウザで `http://localhost:8000/` を開きます。停止するにはターミナルで Ctrl+C。Python の標準ライブラリのみでビルドでき、サーバー契約や npm パッケージのインストールは不要です。生成済み HTML ではなく、`data/` と必要に応じて `tools/`、`assets/` を編集してください。

## 7. GitHub 公式ドキュメント

- [GitHub Pages の公開ソースを設定（GitHub Actions）](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
- [GitHub Pages 用のカスタムドメインを検証](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/verifying-your-custom-domain-for-github-pages)
- [カスタムドメインの管理と DNS 設定](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site)
- [HTTPS の設定](https://docs.github.com/en/pages/getting-started-with-github-pages/securing-your-github-pages-site-with-https)
- [GitHub のファイル編集](https://docs.github.com/en/repositories/working-with-files/managing-files/editing-files)
