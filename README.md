# race

複数のコマンドを並列に実行し、それぞれの終了コードと所要時間をまとめて表示します。テストや静的解析など、互いに独立した処理をまとめて実行するためのツールです。

## インストール

Apple Silicon 搭載の macOS 15 以降に対応しています。ビルドには Xcode Command Line Tools が必要です。

```sh
brew install ai1411/tap/race
brew test ai1411/tap/race
```

Homebrew が Python 3.13 を管理し、Blood 0.0.26 はビルド時だけ使用します。

<details>
<summary>ソースから開発する場合</summary>

Blood 0.0.26 と Python 3.13 を用意し、リポジトリ直下で実行します。

```sh
make check
```

</details>

## 拡張機能

`./race --bench 5 "cmd1" "cmd2"` は各コマンドを入力順に逐次実行し、5周の成功分から最小・中央値・最大を秒単位で表示します。失敗数を別に表示し、タイムアウトは各実行に適用します。

## テストと静的解析を同時に実行する

```sh
race "npm test" "npm run lint" "npm run typecheck"
```

```text
COMMAND              EXIT     TIME
npm run lint            0    1.24s
npm run typecheck       1    2.08s
npm test                0    3.82s

Elapsed  3.85s
Passed   2/3
```

この例では型チェックだけが失敗しています。通常モードではすべてのコマンドの終了を待ち、1つでも失敗した場合は `race` 自体も非ゼロの終了コードを返す設計です。

## 実行モード案

| 指定 | 動作 |
| --- | --- |
| 指定なし | 全コマンドの終了を待ち、結果を一覧表示する |
| `--first-success` | 最初の成功を受けて残りの処理に停止を要求し、終了を確認する |
| `--timeout 30s` | 全体の制限時間を 30 秒に設定する |

同じファイルを上書きする処理や、前のコマンドの出力を使う処理は、順序を決めて実行してください。

## 開発計画

- [x] 各コマンドの出力に識別子を付け、終了コードと経過時間を集計する
- [x] タイムアウトと割り込み時に子プロセスを終了させる
- [x] `--bench` で繰り返し計測し、所要時間のばらつきを表示する

## 設計と実装タスク

[要件定義](docs/requirements.md) · [詳細設計](docs/design.md) · [Issue 一覧](https://github.com/AI1411/race/issues)

P0 は初版、P1 は追加機能です。

<a name="tasks"></a>

| 優先度 | 要件 | タスク | 先行要件 |
| --- | --- | --- | --- |
| P0 | [R01](docs/requirements.md#r01) | [#1 コマンドの解析と並列起動を実装する](https://github.com/AI1411/race/issues/1) | なし |
| P0 | [R02](docs/requirements.md#r02) | [#2 並行するログに実行元を付ける](https://github.com/AI1411/race/issues/2) | R01 |
| P0 | [R03](docs/requirements.md#r03) | [#3 全件の終了を待って結果表と終了コードを返す](https://github.com/AI1411/race/issues/3) | R01、R02 |
| P0 | [R04](docs/requirements.md#r04) | [#4 時間制限と割り込み時の停止処理を実装する](https://github.com/AI1411/race/issues/4) | R03 |
| P0 | [R05](docs/requirements.md#r05) | [#5 最初の成功で残りを停止するモードを追加する](https://github.com/AI1411/race/issues/5) | R04 |
| P1 | [R06](docs/requirements.md#r06) | [#6 反復計測で所要時間の分布を表示する](https://github.com/AI1411/race/issues/6) | R03 |

## 操作例

### 並列ログに番号の代わりに任意のジョブ名を付ける

```sh
race --job test 'npm test' --job lint 'npm run lint'
```

標準出力・標準エラー・結果表・勝者表示に同じ名前を使い、名前を付けずに番号で識別する従来の呼び出しも動く。

### 長時間実行中のジョブと経過時間を表示する

```sh
race --progress 'npm test' 'npm run build'
```

端末で実行中の番号・経過時間・完了数を定期表示し、終了済みジョブを一覧から外す。

### 終了時に失敗とキャンセルを分けて要約する

```sh
race --timeout 30s 'npm test' 'npm run build'
```

通常失敗・起動失敗・時間切れ・割り込み・勝者確定による停止を区別して件数と対象番号を示す。

### ベンチマーク結果に最速の中央値との差を表示する

```sh
race --bench 5 './old' './new'
```

成功した計測の中央値を基に最速との差を表示し、同率最速を区別する。

### コマンドを起動する前に解釈された実行計画を確認する

```sh
race --dry-run --timeout 10s 'npm test' 'npm run lint'
```

ジョブ数、各コマンドの境界、実行方式、制限時間を表示し、シェルを起動しない。
