# internet_speed_display

インターネット回線のダウンロード速度とアップロード速度を測定し、ROS 2のトピックとして配信するパッケージです。

通信速度の測定には `speedtest-cli` を使用しています。
測定結果は文字列と数値配列の2種類で配信するため、ターミナルで確認するほか、別のノードで通信速度のデータを利用することもできます。

## 目次

- [動作環境](#動作環境)
- [インストール](#インストール)
- [ノード](#ノード)
  - [internet_speed_node](#internet_speed_node)
  - [パブリッシュするトピック](#パブリッシュするトピック)
  - [パラメータ](#パラメータ)
- [使い方](#使い方)
  - [ノードの起動](#ノードの起動)
  - [測定結果の確認](#測定結果の確認)
  - [文字列で取得する場合](#文字列で取得する場合)
  - [数値配列で取得する場合](#数値配列で取得する場合)
  - [測定間隔の変更](#測定間隔の変更)
  - [インターネットに接続せずに動作を確認する場合](#インターネットに接続せずに動作を確認する場合)
- [speed_mbps](#speed_mbps)
- [エラー処理](#エラー処理)
- [注意事項](#注意事項)
- [テスト](#テスト)
  - [単体テスト](#単体テスト)
  - [ROS 2の通信テスト](#ros-2の通信テスト)
- [ライセンス](#ライセンス)

## 動作環境

- Ubuntu 24.04
- ROS 2 Jazzy
- Python 3.12

## インストール

ROS 2 Jazzyがインストールされていることを前提とします。

以下の実行例にある `$` はプロンプトを表しています。

### 必要なパッケージのインストール

```bash
$ sudo apt update
$ sudo apt install git python3-colcon-common-extensions python3-pytest ros-jazzy-std-msgs speedtest-cli
```

### パッケージの取得とビルド

```bash
$ mkdir -p ~/robosys3_ws/src
$ cd ~/robosys3_ws/src
$ git clone https://github.com/MILKdaruma/robosys2026-3.git internet_speed_display
$ cd ~/robosys3_ws
$ source /opt/ros/jazzy/setup.bash
$ colcon build --packages-select internet_speed_display
$ source install/setup.bash
```

## ノード

### internet_speed_node

インターネット回線の通信速度を測定し、取得した値をbpsからMbpsに変換して配信します。

起動から0.5秒後に最初の測定を開始し、測定結果を配信してから0.5秒後に次の測定を開始します。

測定にかかる時間は回線状況によって異なるため、配信間隔は一定ではありません。

### パブリッシュするトピック

| トピック名 | メッセージ型 | 内容 |
|---|---|---|
| `/internet_speed` | `std_msgs/msg/String` | 通信速度を文字列で配信 |
| `/internet_speed_mbps` | `std_msgs/msg/Float64MultiArray` | 通信速度を数値配列で配信 |

`/internet_speed_mbps` の配列には以下の順番で測定結果が格納されます。

- `data[0]`：ダウンロード速度（Mbps）
- `data[1]`：アップロード速度（Mbps）

サブスクライブするトピックはありません。

### パラメータ

| パラメータ名 | 型 | 初期値 | 内容 |
|---|---|---|---|
| `interval_sec` | double | 0.5 | 次の測定までの待ち時間（秒） |
| `sample_json` | string | 空文字列 | 動作確認用の固定測定値 |

## 使い方

### ノードの起動

1つ目のターミナルで以下のコマンドを実行します。

```bash
$ source /opt/ros/jazzy/setup.bash
$ source ~/robosys3_ws/install/setup.bash
$ ros2 run internet_speed_display internet_speed_node
```

### 測定結果の確認

ノードを起動したまま、別のターミナルを開きます。

```bash
$ source /opt/ros/jazzy/setup.bash
$ source ~/robosys3_ws/install/setup.bash
```

トピックの一覧を確認します。

```bash
$ ros2 topic list
/internet_speed
/internet_speed_mbps
/parameter_events
/rosout
```

### 文字列で取得する場合

```bash
$ ros2 topic echo /internet_speed
data: 'Download Speed: 10.71 Mbps, Upload Speed: 10.38 Mbps'
---
data: 'Download Speed: 12.97 Mbps, Upload Speed: 8.93 Mbps'
---
```

### 数値配列で取得する場合

```bash
$ ros2 topic echo /internet_speed_mbps
layout:
  dim: []
  data_offset: 0
data:
- 10.71
- 10.38
---
```

上記の測定結果は一例です。実際の値は使用する回線や測定時の通信状況によって変わります。

### 測定間隔の変更

`interval_sec` を変更することで、測定終了から次の測定を開始するまでの待ち時間を変更できます。

例えば、待ち時間を10秒にする場合は以下のコマンドで起動します。

```bash
$ ros2 run internet_speed_display internet_speed_node --ros-args -p interval_sec:=10.0
```

指定できる範囲は0.001秒以上86400秒以下です。

### インターネットに接続せずに動作を確認する場合

`sample_json` に測定値を指定すると、実際に通信速度を測定せずにトピックの配信を確認できます。

```bash
$ ros2 run internet_speed_display internet_speed_node --ros-args -p 'sample_json:=json:{"download":10710000,"upload":10380000}'
```

別のターミナルから測定結果を取得します。

```bash
$ ros2 topic echo --once /internet_speed
data: 'Download Speed: 10.71 Mbps, Upload Speed: 10.38 Mbps'
---
```

ノードを停止する場合は `Ctrl+C` を押してください。

## speed_mbps

JSON形式の測定結果を標準入力から受け取り、通信速度をbpsからMbpsに変換するコマンドです。

`download` にダウンロード速度、`upload` にアップロード速度をbps単位で入力します。

出力の1列目がダウンロード速度、2列目がアップロード速度です。

### 実行例

```bash
$ echo '{"download":100000000,"upload":50000000}' | ros2 run internet_speed_display speed_mbps
100.00 50.00
```

複数行の入力にも対応しています。

```bash
$ printf '%s\n' '{"download":100000000,"upload":50000000}' '{"download":200000000,"upload":80000000}' | ros2 run internet_speed_display speed_mbps
100.00 50.00
200.00 80.00
```

`cut` コマンドと組み合わせることで、ダウンロード速度のみを取り出すこともできます。

```bash
$ echo '{"download":100000000,"upload":50000000}' | ros2 run internet_speed_display speed_mbps | cut -d ' ' -f 1
100.00
```

## エラー処理

以下の場合は標準エラー出力にエラー内容を表示し、終了ステータス1で終了します。

- 入力がない場合
- JSONの形式が正しくない場合
- `download` または `upload` が不足している場合
- 通信速度に負の値や数値以外の値を指定した場合
- 有限でない数値を指定した場合
- 測定間隔が指定できる範囲を外れている場合
- 通信速度の測定に失敗した場合
- 測定時間が120秒を超えた場合

正常終了時の終了ステータスは0です。

## 注意事項

- 通信速度の測定にはインターネット接続が必要です。
- 測定のたびに外部サーバーとの通信が発生します。
- 測定間隔を短くすると通信量が増えるため、従量制の回線を使用する場合は注意してください。
- 回線状況や測定先のサーバーによって測定結果に差が生じます。

## テスト

GitHub Actionsを使用して、以下の環境でテストを行っています。

- Ubuntu 24.04
- ROS 2 Jazzy
- Python 3.10、3.11、3.12、3.13、3.14

ROS 2の通信テストにはPython 3.12を使用しています。

### 単体テスト

通信速度の単位変換、複数行の入力、不正な入力や測定失敗時の処理を確認しています。

```bash
$ cd ~/robosys3_ws/src/internet_speed_display
$ bash test.bash
```

### ROS 2の通信テスト

ノードを起動し、配信された2種類のトピックから正しい値を取得できるか確認しています。

回線状況によってテスト結果が変わらないように、固定の測定値を使用しています。

```bash
$ source /opt/ros/jazzy/setup.bash
$ cd ~/robosys3_ws
$ source install/setup.bash
$ colcon test --python-testing pytest --packages-select internet_speed_display --return-code-on-test-failure
$ colcon test-result --verbose
$ bash src/internet_speed_display/test/ros.bash
```

## ライセンス

このソフトウェアは[BSD-3-Clause](LICENSE)の条件に従って使用および再配布できます。

旧版では、Ryuichi Ueda氏の[講義資料](https://github.com/ryuichiueda/slides_marp/tree/master/robosys2024)（CC BY-SA 4.0）とTaro Suzuki氏の[講義資料](https://github.com/tarolab-cit/lectures/tree/main/robosys2026)（CC BY-SA 4.0）に含まれるコードの一部を著者の許可を得て使用しています。

© 2026 Teruma Yamamoto
