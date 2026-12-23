# GitHub Steam Card

[![Steam activity card](./steam.svg)](https://steamcommunity.com/profiles/76561198835243757/)

Steamの公開プロフィールを、アバターと装着中のフレームを埋め込んだSVGに変換します。Python 3.10以上の標準ライブラリだけで動作します。

## 自分のカードを作る

1. このリポジトリをフォークして、Steamのプロフィールとゲームの詳細を公開し、実績数と平均達成率のショーケースを表示します。
2. `.github/workflows/refresh.yml` の17桁のSteamIDと、このREADMEのリンクを自分のものに変更します。
3. GitHub Actionsを有効にし、Refresh Steam card を実行します。画像の保存にはリポジトリへの書き込み権限が必要です。
4. 下の OWNER を自分のGitHubユーザー名に置き換え、プロフィールREADMEに貼ります。公開表示には画像にアクセスできる公開リポジトリが必要です。

```markdown
![Steam](https://raw.githubusercontent.com/OWNER/github-steam-card/main/steam.svg)
```

## 更新とデータ

6時間ごとにSteam Communityの英語版公開プロフィールから、レベル、ゲーム数、解除した実績数、ゲームの平均達成率を読み取ります。APIキーは不要です。アバターとフレームはSteam CDNから取得します。フレームがない場合は白枠になります。

取得に失敗した場合は画像を上書きしません。公開リポジトリのGit履歴には以前の画像も残ります。Steamのページ構造が変わると取得できなくなる場合があります。

文字と星座に斜めの光が走ります。端末の視差効果を減らす設定に対応しています。

## ローカルで試す

```sh
python3 -m unittest -v
python3 card.py 76561198835243757
```

SteamおよびSteamロゴはValve Corporationの商標です。このプロジェクトは非公式です。
