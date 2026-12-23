# internet_speed_display

インターネット回線のダウンロード速度とアップロード速度を測定し、測定結果をROS 2のトピックに配信するパッケージです。

測定結果は文字列と数値配列の2種類で取得できます。

## 目次

- [概要](#概要)
- [動作環境](#動作環境)
- [インストール](#インストール)
- [ノード](#ノード)
- [トピック](#トピック)
- [実行方法](#実行方法)
- [実行例](#実行例)
- [測定結果の変換](#測定結果の変換)
- [エラー処理](#エラー処理)
- [注意事項](#注意事項)
- [テスト](#テスト)
- [ライセンス](#ライセンス)

## 概要

speedtest-cliを使用してインターネット回線の通信速度を測定します。

測定した通信速度をbpsからMbpsに変換し、ROS 2のトピックに配信します。

数値配列のトピックを使用することで、ほかのROS 2ノードから通信速度を取得できます。

## 動作環境

- Ubuntu 24.04
- ROS 2 Jazzy
- Python 3.12
- speedtest-cli

## インストール

ROS 2 Jazzyがインストールされている環境で実行してください。

行頭の `$` はプロンプトです。コマンドを入力するときは省いてください。

### 必要なソフトウェアのインストール

```bash
$ sudo apt update
$ sudo apt install git python3-colcon-common-extensions python3-pytest ros-jazzy-std-msgs speedtest-cli
```

### パッケージの取得

```bash
$ mkdir -p ~/robosys3_ws/src
$ cd ~/robosys3_ws/src
$ git clone https://github.com/MILKdaruma/robosys2026-3.git internet_speed_display
```

### ビルド

```bash
$ source /opt/ros/jazzy/setup.bash
$ cd ~/robosys3_ws
$ colcon build --packages-select internet_speed_display
$ source install/setup.bash
```

## ノード

### internet_speed_node

インターネット回線のダウンロード速度とアップロード速度を測定し、測定結果を2種類のトピックに配信します。

既定では起動から3秒後に測定を開始し、測定終了から3秒後に次の測定を開始します。

### パラメータ

| パラメータ名 | 型 | 初期値 | 内容 |
|---|---|---|---|
| `interval_sec` | double | 3.0 | 測定終了から次の測定開始までの待ち時間（秒） |
| `sample_json` | string | 空文字列 | 外部通信を行わずに使用する固定測定値 |

## トピック

| トピック名 | メッセージ型 | 内容 |
|---|---|---|
| `/internet_speed` | `std_msgs/msg/String` | ダウンロード速度とアップロード速度の文字列 |
| `/internet_speed_mbps` | `std_msgs/msg/Float64MultiArray` | ダウンロード速度とアップロード速度の数値配列 |

通信速度の単位はMbpsです。

数値配列の各要素は以下のとおりです。

- `data[0]` はダウンロード速度
- `data[1]` はアップロード速度

## 実行方法

### ノードの起動

1つ目のターミナルで以下のコマンドを実行します。

```bash
$ source /opt/ros/jazzy/setup.bash
$ source ~/robosys3_ws/install/setup.bash
$ ros2 run internet_speed_display internet_speed_node
```

### トピックの確認

2つ目のターミナルで以下のコマンドを実行します。

```bash
$ source /opt/ros/jazzy/setup.bash
$ source ~/robosys3_ws/install/setup.bash
$ ros2 topic list
```

### 通信速度の表示

```bash
$ ros2 topic echo /internet_speed
```

### 数値配列の取得

```bash
$ ros2 topic echo /internet_speed_mbps
```

### 測定間隔の変更

測定終了から次の測定開始までの待ち時間を10秒に設定する場合は、起動中のノードを停止して以下のコマンドを実行します。

```bash
$ ros2 run internet_speed_display internet_speed_node --ros-args -p interval_sec:=10.0
```

測定間隔は0.001秒以上86400秒以下の範囲で小数として指定してください。

## 実行例

### 文字列による測定結果

以下は測定結果の一例です。

```text
data: 'Download Speed: 10.71 Mbps, Upload Speed: 10.38 Mbps'
---
data: 'Download Speed: 12.97 Mbps, Upload Speed: 8.93 Mbps'
---
```

### 数値配列による測定結果

```text
layout:
  dim: []
  data_offset: 0
data:
- 10.71
- 10.38
---
```

### 外部通信を行わない動作確認

固定の測定値を指定することで、インターネット回線の速度測定を行わずにトピックの配信を確認できます。

```bash
$ ros2 run internet_speed_display internet_speed_node --ros-args -p 'sample_json:=json:{"download":10710000,"upload":10380000}'
```

別のターミナルで以下のコマンドを実行します。

```bash
$ source /opt/ros/jazzy/setup.bash
$ source ~/robosys3_ws/install/setup.bash
$ ros2 topic echo --once /internet_speed
data: 'Download Speed: 10.71 Mbps, Upload Speed: 10.38 Mbps'
---
```

## 測定結果の変換

`speed_mbps` は標準入力からJSON形式の測定結果を読み取り、bpsからMbpsに変換します。

- `download` はダウンロード速度（bps）
- `upload` はアップロード速度（bps）

入力には0以上の有限な数値を指定してください。

標準出力の1列目はダウンロード速度、2列目はアップロード速度です。

### 1行の入力

```bash
$ echo '{"download":100000000,"upload":50000000}' | ros2 run internet_speed_display speed_mbps
100.00 50.00
```

### 複数行の入力

```bash
$ printf '%s\n' '{"download":100000000,"upload":50000000}' '{"download":200000000,"upload":80000000}' | ros2 run internet_speed_display speed_mbps
100.00 50.00
200.00 80.00
```

### ダウンロード速度のみを取得する場合

```bash
$ echo '{"download":100000000,"upload":50000000}' | ros2 run internet_speed_display speed_mbps | cut -d ' ' -f 1
100.00
```

## エラー処理

以下の場合は標準エラー出力に原因を表示し、終了ステータス1で終了します。


- 入力が空の場合
- JSON形式が正しくない場合
- 必要な項目が不足している場合
- 数値以外が入力された場合
- 負の値が入力された場合
- 通信速度の測定に失敗した場合
- 測定時間が120秒を超えた場合

正常終了時の終了ステータスは0です。

複数行の入力でエラーが発生した場合、エラーより前の行の計算結果は標準出力に残ります。

## 注意事項

- 回線速度の測定にはインターネット接続が必要です。
- 測定時には外部サーバーとのデータ通信が発生します。
- 回線状況や測定先のサーバーによって測定結果は変化します。
- 実際の配信間隔には測定時間が含まれます。
- ノードを停止する場合はCtrl+Cを押してください。

## テスト

GitHub Actionsでは以下の環境で自動テストを行うように設定しています。

### Python単体テスト

- Ubuntu 24.04
- Python 3.10、3.11、3.12、3.13、3.14

通信速度の単位変換、複数行入力、異常入力、測定失敗時の処理を確認します。

```bash
$ cd ~/robosys3_ws/src/internet_speed_display
$ bash test.bash
```

### ROS 2通信テスト

- Ubuntu 24.04
- ROS 2 Jazzy
- Python 3.12

固定の測定値を使用してトピックの配信と受信を確認します。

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

旧版ではRyuichi Ueda氏の[講義資料](https://github.com/ryuichiueda/slides_marp/tree/master/robosys2024)（CC BY-SA 4.0）とTaro Suzukiの[講義資料](https://github.com/tarolab-cit/lectures/tree/main/robosys2026)（CC BY-SA 4.0）のコードの一部を著者の許可を得て使用しています。

© 2026 Teruma Yamamoto
