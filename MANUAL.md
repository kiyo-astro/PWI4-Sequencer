# PWI4 Sequencer for SSDL BULL's-eye マニュアル

Version 3.0.0（Build 2026121630001）／最終更新 2026-12-18

PWI4 Sequencer は，望遠鏡制御ソフトウェア PlaneWave Interface 4（PWI4）の操作を，テキストで書いたシーケンスファイルに従って自動で実行する Windows 用アプリケーションです．
望遠鏡の起動・終了，指定座標への導入，人工天体の追尾，SharpCap との連携（Plate Solve，撮像）を，上から順に 1 行ずつ実行します．

> ⚠ シーケンスの実行中は，PWI4 及び望遠鏡を確認し，危険な動作がないか常に注意してください．

## 目次

- [1. インストール](#1-インストール)
- [2. シーケンスの実行](#2-シーケンスの実行)
- [3. 望遠鏡の起動・終了](#3-望遠鏡の起動終了)
- [4. シーケンスファイルの作成](#4-シーケンスファイルの作成)
- [5. シーケンス一覧](#5-シーケンス一覧)
- [6. SharpCap 連携](#6-sharpcap-連携)
- [7. SharpCap 連携を設定しない場合の Plate Solve](#7-sharpcap-連携を設定しない場合の-plate-solve)
- [8. シーケンス作成例](#8-シーケンス作成例)
- [9. アップデート](#9-アップデート)
- [更新履歴](#更新履歴)
- [今後の予定](#今後の予定)
- [お問い合わせ](#お問い合わせ)

---

## 1. インストール

### 1.1 インストール

1. [`dist/PWI4 Sequencer.zip`](dist/PWI4%20Sequencer.zip) をダウンロードします．
2. インストールしたい場所で解凍します．`PWI4 Sequencer` フォルダができます．

PWI4 Sequencer は，同じ PC で動いている PWI4 に接続します．PWI4 がインストールされた PC に置いてください．

### 1.2 パッケージ内容

`PWI4 Sequencer` フォルダには，以下のファイル・フォルダが入っています．

| 名前 | 内容 |
|---|---|
| `PWI4 Sequencer.exe` * | アプリケーション本体 |
| `README.txt` * | バージョン情報・更新履歴（Help > Version history で表示されます） |
| `example` * | シーケンスファイルの作成例 |
| `SharpCap sequence` * | SharpCap 連携を設定しない場合の Plate Solve 用ファイル |
| `_internal` * | 動作に必要なファイルと設定ファイル |

> ⚠ \* がついたファイル・フォルダは，動作に必要なため，削除しないでください．

---

## 2. シーケンスの実行

### 2.1 画面の見方

![メイン画面](docs/manual/main_window.png)

（画面は ver 2.0.0 のものです．ver 3.0.0 でも配置は同じです．）

| 場所 | 内容 |
|---|---|
| 左上の表 | シーケンスの一覧．`Status`（状態），`Execution time`（実行のタイミング），`Sequence`（内容）を表示します |
| 左下 `Raw sequence text` | シーケンスファイルの中身そのもの．直接書き換えることができます |
| 右上 `Execution monitor` | 開いているファイル，実行中のシーケンス，次のシーケンス |
| 右下 `Output` | シーケンスの実行状況 |
| 右上のボタン | `New`（新規作成），`Open`（開く），`Save`（保存），`Save As`（別名で保存） |

### 2.2 シーケンスの実行

1. PlaneWave Interface 4（PWI4）を起動します．
2. `PWI4 Sequencer.exe` を実行します．
3. 右上の `Open` ボタンから，読み込むシーケンスファイル（`.pws`，`.txt`）を選択します．
4. 右側の `Run sequence` ボタンをクリックし，シーケンスを実行します．

> ⚠ 初回起動時は Windows Defender によるセキュリティ警告が表示される場合があります．起動できない場合は，管理者権限で実行してください．

実行前に，シーケンス全体の書き方が確認されます．SharpCap 関連のシーケンスに問題がある場合は，行番号と理由が `Output` に表示され，シーケンスは開始されません．

```
 X ERROR : Line 6: SHARPCAP without END SHARPCAP
 X Sequence was not started
```

### 2.3 Output の表示

`Output` には，シーケンスの実行状況が表示されます．内容に応じて色が異なります．

**(1) 緑色：シーケンスの実行または完了**

```
=> START RUNNING SEQUENCE FILE C:/.../example/startup_sequence.pws      シーケンスファイルの実行開始
-> RUNNING SEQUENCE CONNECTPWI4                                         各シーケンスの開始
 □ DONE SEQUENCE CONNECTPWI4                                            各シーケンスの完了
 ■ FINISHED ALL SEQUENCE C:/.../example/startup_sequence.pws            シーケンスファイルの実行完了
```

**(2) 青色：確認の要求**

操作者の確認が必要なときは，`Output` に青色で表示されると同時に，確認ウィンドウが開きます．

```
 * Remove telescope cover, set a sensor, then press OK to start home mount :
```

確認ウィンドウで `OK` を押すと次に進みます．`キャンセル` を押すと，シーケンスはそこで終了します．

**(3) 黄色：警告**

```
 ! WARNING : Remove telescope cover and Set a sensor with telescope
```

**(4) 赤色：エラーまたはシーケンスの強制終了**

```
 X ERROR : PWI4 Application is not opened
 X Sequence terminated
```

### 2.4 シーケンスの強制終了

実行中に `Stop runner` ボタンを押すと，シーケンスを強制終了します．

> ⚠ シーケンスの強制終了は，望遠鏡の非常停止と同義ではありません．望遠鏡の追尾や導入は止まらないことがあります．強制終了したときは，必ず望遠鏡の状態を目視及び PWI4 上で確認してください．

SharpCap 連携を使っている場合は，このアプリが SharpCap で始めた撮像の手順や Plate Solve も止まります．

---

## 3. 望遠鏡の起動・終了

望遠鏡の起動・終了操作は，シーケンスを用いて自動で行うことができます．そのためのシーケンスファイルは，`example` フォルダに入っています．

### 3.1 望遠鏡の起動

1. 望遠鏡の主電源を入れます．
2. PlaneWave Interface 4 を起動します．
3. PWI4 Sequencer を起動します．
4. シーケンス `example/startup_sequence.pws` を実行します．
5. 自動で望遠鏡への接続・モーターの起動（極軸の固定）が行われます．
6. 下記が `Output` 及び確認ウィンドウに表示されたら，指示に従って望遠鏡の蓋を取り外し，センサを取り付けます．

   ```
    ! WARNING : Remove telescope cover and Set a sensor with telescope
    * Remove telescope cover, set a sensor, then press OK to start home mount :
   ```

   ![起動時の確認ウィンドウ](docs/manual/startup_dialog.png)

7. 望遠鏡の蓋の取り外し・センサの取り付けが終わったら，`OK` をクリックします．
8. 自動で望遠鏡がホームポジションに移動します．
9. シーケンスの完了メッセージが表示されたら，望遠鏡の起動操作は完了です．

   ```
    □ DONE SEQUENCE STARTPWI4
    ■ FINISHED ALL SEQUENCE C:/.../example/startup_sequence.pws
   ```

### 3.2 望遠鏡の終了

1. シーケンス `example/shutdown_sequence.pws` を実行します．
2. 自動で望遠鏡がホームポジションに移動します．
3. 下記が `Output` 及び確認ウィンドウに表示されたら，指示に従って望遠鏡の蓋を取り付け，センサを取り外します．

   ```
    ! WARNING : Set telescope cover and Remove a sensor from telescope
    * Set telescope cover, remove sensor, then press OK to disable motors :
   ```

   ![終了時の確認ウィンドウ](docs/manual/shutdown_dialog.png)

4. 望遠鏡の蓋の取り付け・センサの取り外しが終わったら，`OK` をクリックします．
5. 自動でモーターの無効化（極軸の固定解除）・望遠鏡の接続解除が行われます．
6. 下記の完了メッセージが表示されたら，望遠鏡の主電源を落とします．

   ```
    ! WARNING : DO NOT FORGET TO SHUT DOWN MASTER POWER OF TELESCOPE!!!
    □ DONE SEQUENCE QUITPWI4
    ■ FINISHED ALL SEQUENCE C:/.../example/shutdown_sequence.pws
   ```

> ⚠ モーターを無効化すると，極軸の固定が解除されます．望遠鏡のバランスが取れていることを確認してから `OK` を押してください．

---

## 4. シーケンスファイルの作成

### 4.1 シーケンスファイルの概要

シーケンスファイルは，以下のように記述されたテキスト形式のファイルです．

```
################################################################################
# EXAMPLE SEQUENCE FOR BULL'S EYE SEQUENCER                                    #
# WRITTEN BY KIYOAKI OKUDAIRA AT 2025-07-20                                    #
################################################################################

CONNECTPWI4
GOTORADEC RA=20:47:55.0 DEC=+10:22:31.8 AT=ASAP
TRACKSAT 40267 FROM=2025-07-19T22:11:10 TO=ALT=15
```

拡張子は `.pws`（推奨）または `.txt` です．文字コードは UTF-8 で保存してください．

### 4.2 記述方法

シーケンスファイルには，実行するシーケンスを，実行する順番に 1 行ずつ記述します．空白行及びコメント行（行頭に `#` を付けた行）は無視されます．

上記の例では，

- 1～4 行目：コメント行（実行されない）
- 5 行目：空白行（実行されない）
- 6 行目：PWI4 に接続
- 7 行目：赤道座標 RA=20:47:55.0，DEC=+10:22:31.8（J2000）に導入
- 8 行目：2025 年 7 月 19 日 22 時 11 分 10 秒から人工天体（NORAD ID：40267）の追尾を開始し，仰角が 15 度を下回ったら追尾を終了

というシーケンスが記述されており，上の行から順番に実行されます．

記述するときは，次の点に注意してください．

- シーケンス名とオプションは**大文字**で書きます．
- シーケンス名とオプションの間は，**半角スペース 1 個**で区切ります．
- 時刻は地方時（コンピュータの設定時刻）を `YYYY-MM-DDThh:mm:ss` の形式で書きます．
- 赤経は `hh:mm:ss.s`（時・分は 2 桁），赤緯は `±dd:mm:ss.s` の形式で書きます．

文法エラーが含まれる行は，エラーメッセージとともに無視され，次の行に移ります．例えば，

```
CONNECTPWI4
GORADEC RA=20:47:55.0 DEC=+10:22:31.8 AT=ASAP
TRACKSAT 40267 FROM=2025-07-19T22:11:10 TO=ALT=15
```

の場合，2 行目は存在しないシーケンス `GORADEC` が含まれているため，

```
 X ERROR : Sequence "GORADEC RA=20:47:55.0 DEC=+10:22:31.8 AT=ASAP" includes unsupported syntax or utility
```

と表示され，2 行目は無視されて 3 行目が実行されます．

> ⚠ エラーのあった行を飛ばして次の行が実行されるため，導入に失敗したまま追尾や撮像が始まることがあります．実行前にシーケンスの内容をよく確認してください．

### 4.3 エディタでの編集

シーケンスは，画面上で作成・編集することができます．

| ボタン | 動作 |
|---|---|
| `+ Add` | シーケンスを末尾に追加します．`Block type` でシーケンスの種類を選び，各欄に値を入れます |
| `Edit` | 選択したシーケンスを編集します |
| `Delete` | 選択したシーケンスを削除します |
| `↑` `↓` | 選択したシーケンスの順番を入れ替えます |
| `Import raw text to blocks` | `Raw sequence text` に直接書いた内容を，上の表に反映します |

`Raw sequence text` を直接書き換えた場合も，`Run sequence` を押した時点の内容が実行されます．
`Save` または `Save As` で，`Raw sequence text` の内容がファイルに保存されます．

表の `Execution time` には，そのシーケンスが実行されるタイミングが表示されます．

| 表示 | 意味 |
|---|---|
| `ASAP` | 前のシーケンスが終わったらすぐ |
| `2025-07-20 21:10:10` | 指定した時刻 |
| `Input` | 確認ウィンドウで `OK` が押されたとき |
| `El < 15 deg` | 望遠鏡の仰角が指定の値を下回ったとき |
| `El >= 20 deg` | 望遠鏡の仰角が指定の値以上になったとき |
| `Sat El >= 20 deg` | 人工天体の仰角が指定の値以上になったとき |

---

## 5. シーケンス一覧

| 分類 | シーケンス | 内容 |
|---|---|---|
| セットアップ | [`CONNECTPWI4`](#connectpwi4plane-wave-interface-4-との接続) | PWI4 との接続 |
| | [`STARTPWI4`](#startpwi4望遠鏡の起動) | 望遠鏡の起動 |
| | [`QUITPWI4`](#quitpwi4望遠鏡の終了) | 望遠鏡の終了 |
| 待機 | [`WAITUNTIL`](#waituntil指定の時刻まで待機) | 指定の時刻まで待機 |
| | [`WAITALTBELOW`](#waitaltbelow望遠鏡が指定の仰角を下回るまで待機) | 望遠鏡が指定の仰角を下回るまで待機 |
| | [`WAITENTER`](#waitenter確認があるまで待機) | 確認があるまで待機 |
| 望遠鏡の導入 | [`GOTORADEC`](#gotoradec指定の赤道座標j2000に導入) | 赤道座標（J2000）に導入 |
| | [`GOTOALTAZ`](#gotoaltaz指定の仰角方位角に導入) | 仰角・方位角に導入 |
| | [`GOTOAPPARENTRADEC`](#gotoapparentradec指定の赤道座標apparentに導入) | 赤道座標（Apparent）に導入 |
| 衛星追尾 | [`TRACKSAT`](#tracksat指定した人工天体を追尾) | 人工天体を追尾 |
| Advanced | [`ENABLETRACKSTAR`](#enabletrackstar恒星追尾を開始) | 恒星追尾を開始 |
| | [`DISABLETRACKSTAR`](#disabletrackstar恒星追尾を終了) | 恒星追尾を終了 |
| | [`STOPMOUNT`](#stopmount追尾を終了し望遠鏡を静止) | 追尾を終了し，望遠鏡を静止 |
| | [`CONFIGSPACETRACK`](#configspacetrackspace-trackorg-のアカウント情報を設定保存) | Space-Track.org のアカウント情報を設定 |
| SharpCap 連携 | [`SCSOLVEANDSYNC`](#scsolveandsyncplate-solve-をして結果を-pwi4-に同期) | Plate Solve をして，結果を PWI4 に同期 |
| | [`SCLOADPROFILE`](#scloadprofileキャプチャプロファイルの読み込み) | キャプチャプロファイルの読み込み |
| | [`SHARPCAP ... END SHARPCAP`](#sharpcap--end-sharpcapsharpcap-の手順を実行) | SharpCap の手順（撮像など）を実行 |

以下，文法の `[ ]` は省略できるオプション，`|` はいずれか 1 つを選ぶことを表します．

### 5.1 セットアップ

#### CONNECTPWI4：Plane Wave Interface 4 との接続

```
CONNECTPWI4
```

望遠鏡制御ソフトウェア PlaneWave Interface 4（PWI4）と接続します．
望遠鏡を制御するシーケンスでは，原則として最初にこのシーケンスの実行が必要です．

PWI4 が起動していない場合は，エラーとともに確認ウィンドウが開きます．PWI4 を起動してから `OK` を押してください．

#### STARTPWI4：望遠鏡の起動

```
STARTPWI4
```

望遠鏡の起動操作を行います．
望遠鏡への接続，モーターの起動（極軸の固定），ホームポジションへの移動を行います．
手順は [3.1 望遠鏡の起動](#31-望遠鏡の起動) を参照してください．

#### QUITPWI4：望遠鏡の終了

```
QUITPWI4
```

望遠鏡の終了操作を行います．
ホームポジションへの移動，モーターの無効化，望遠鏡の切断を行います．
手順は [3.2 望遠鏡の終了](#32-望遠鏡の終了) を参照してください．

### 5.2 待機

#### WAITUNTIL：指定の時刻まで待機

```
WAITUNTIL YYYY-MM-DDThh:mm:ss
```

指定した時刻まで，次のシーケンスの実行を待機します．
時刻は地方時（コンピュータの設定時刻）を指定します．

例：2025 年 7 月 20 日 21 時 10 分 10 秒（地方時）まで待機

```
WAITUNTIL 2025-07-20T21:10:10
```

#### WAITALTBELOW：望遠鏡が指定の仰角を下回るまで待機

```
WAITALTBELOW 仰角(deg)
```

望遠鏡が指定した仰角を下回るまで，次のシーケンスの実行を待機します．
仰角が減少しているときに，指定した仰角を下回った場合にのみ，次のシーケンスへ移ります．

例：望遠鏡の仰角が 15.0 度を下回るまで待機

```
WAITALTBELOW 15.0
```

#### WAITENTER：確認があるまで待機

```
WAITENTER
```

確認ウィンドウで `OK` が押されるまで，次のシーケンスの実行を待機します．`キャンセル` を押すと，シーケンスは終了します．

### 5.3 望遠鏡の導入

導入のシーケンスは，目標との差が両軸とも 2 秒角未満になったときに完了します．

#### GOTORADEC：指定の赤道座標（J2000）に導入

```
GOTORADEC RA=hh:mm:ss DEC=±dd:mm:ss AT=YYYY-MM-DDThh:mm:ss|ASAP|ENTER
```

`AT` で指定した時刻に，望遠鏡を指定した赤道座標（J2000）に導入し，恒星追尾を行います．

- `AT=ASAP`：時刻を待たずに実行します．
- `AT=ENTER`：確認ウィンドウで `OK` が押されたときに実行します．

例：2025 年 7 月 20 日 21 時 10 分 10 秒（地方時）に赤道座標（J2000）(RA, Dec) = (20:47:55.0, +10:22:31.8) に導入

```
GOTORADEC RA=20:47:55.0 DEC=+10:22:31.8 AT=2025-07-20T21:10:10
```

例：すぐに赤道座標（J2000）(RA, Dec) = (11:37:11.2, -10:23:44.1) に導入

```
GOTORADEC RA=11:37:11.2 DEC=-10:23:44.1 AT=ASAP
```

#### GOTOALTAZ：指定の仰角・方位角に導入

```
GOTOALTAZ ALT=dd.dddd AZ=ddd.dddd AT=YYYY-MM-DDThh:mm:ss|ASAP|ENTER
```

`AT` で指定した時刻に，望遠鏡を指定した仰角・方位角に導入し，静止させます．
`AT` の書き方は `GOTORADEC` と同じです．

例：2025 年 7 月 20 日 21 時 10 分 10 秒（地方時）に仰角 33.22 度，方位角 279.5 度に導入

```
GOTOALTAZ ALT=33.22 AZ=279.5 AT=2025-07-20T21:10:10
```

例：すぐに仰角 15.5987 度，方位角 60 度に導入

```
GOTOALTAZ ALT=15.5987 AZ=60 AT=ASAP
```

#### GOTOAPPARENTRADEC：指定の赤道座標（Apparent）に導入

```
GOTOAPPARENTRADEC RA=hh:mm:ss DEC=±dd:mm:ss AT=YYYY-MM-DDThh:mm:ss|ASAP|ENTER
```

`AT` で指定した時刻に，望遠鏡を指定した赤道座標（Apparent，視位置）に導入し，恒星追尾を行います．
`AT` の書き方は `GOTORADEC` と同じです．

例：2025 年 7 月 20 日 21 時 10 分 10 秒（地方時）に赤道座標（Apparent）(RA, Dec) = (20:47:55.0, +10:22:31.8) に導入

```
GOTOAPPARENTRADEC RA=20:47:55.0 DEC=+10:22:31.8 AT=2025-07-20T21:10:10
```

### 5.4 衛星追尾

#### TRACKSAT：指定した人工天体を追尾

```
TRACKSAT nnnnn|CUSTOM FROM=YYYY-MM-DDThh:mm:ss|ASAP|ALT=dd.dddd|ENTER TO=YYYY-MM-DDThh:mm:ss|ALT=dd.dddd|ENTER|FALSE
```

第 1 オプションで指定した人工天体を，`FROM` で指定した条件から `TO` で指定した条件まで追尾します．追尾を終了すると，望遠鏡は静止します．

**第 1 オプション：追尾する人工天体**

- NORAD カタログ番号：最新の 2 行軌道要素（TLE）をダウンロードして追尾します．
  取得元は，標準では CelesTrak です．Space-Track.org のアカウント情報を設定すると，Space-Track.org から取得します（[CONFIGSPACETRACK](#configspacetrackspace-trackorg-のアカウント情報を設定保存) を参照）．Space-Track.org から取得できなかった場合は，CelesTrak から取得します．
- `CUSTOM`：コンピュータ内に保存した TLE ファイルを選択して追尾します．
  TLE ファイルは，1 行目に名前，2・3 行目に 2 行軌道要素を書いたテキストファイル（`.txt`，`.tle`，UTF-8）です．

**FROM：追尾の開始条件**

- 時刻：指定した時刻に追尾を開始します．
- `FROM=ASAP`：時刻を待たずに追尾を開始します．
- `FROM=ENTER`：確認ウィンドウで `OK` が押されたときに追尾を開始します．
- `FROM=ALT=dd.dddd`：人工天体の仰角が，指定した値（度）以上になったときに追尾を開始します．
  人工天体の仰角は，TLE と PWI4 に設定された観測地点から，SPICE Toolkit 及び Satphotometry Library を用いて計算されます．
  追尾開始の予想時刻（2 時間先まで）と，5 秒ごとの人工天体の位置が `Output` に表示されます．
  人工天体が指定した仰角を既に上回っていた場合は，すぐに追尾を開始します．

**TO：追尾の終了条件**

- 時刻：指定した時刻に追尾を終了します．
- `TO=ALT=dd.dddd`：望遠鏡の仰角が減少しているときに，指定した値（度）を下回ったら追尾を終了します．望遠鏡の仰角は PWI4 の値が使われます．
- `TO=ENTER`：確認ウィンドウで `OK` が押されたときに追尾を終了します．
- `TO=FALSE`：追尾を続けたまま，次のシーケンスへ移ります．追尾を終了するには，後で [`STOPMOUNT`](#stopmount追尾を終了し望遠鏡を静止) を実行します．

例：2025 年 7 月 20 日 21 時 10 分 10 秒（地方時）から 2025 年 7 月 20 日 21 時 14 分 30 秒（地方時）まで，NORAD CAT ID 40301 の人工天体を追尾

```
TRACKSAT 40301 FROM=2025-07-20T21:10:10 TO=2025-07-20T21:14:30
```

例：人工天体の仰角が 10 度以上になってから，望遠鏡の仰角が 15 度を下回るまで，NORAD CAT ID 25544 の人工天体を追尾

```
TRACKSAT 25544 FROM=ALT=10 TO=ALT=15
```

例：すぐに，確認ウィンドウで `OK` が押されるまで，TLE ファイルを選択して人工天体を追尾

```
TRACKSAT CUSTOM FROM=ASAP TO=ENTER
```

例：すぐに NORAD CAT ID 10581 の人工天体を追尾し，次のシーケンスへ移行

```
TRACKSAT 10581 FROM=ASAP TO=FALSE
```

### 5.5 Advanced

#### ENABLETRACKSTAR：恒星追尾を開始

```
ENABLETRACKSTAR
```

望遠鏡の恒星追尾を開始します．
`GOTORADEC` の実行時には，導入後に自動的に恒星追尾が開始されるため，このシーケンスの実行は不要です．

#### DISABLETRACKSTAR：恒星追尾を終了

```
DISABLETRACKSTAR
```

望遠鏡の恒星追尾を終了します．

#### STOPMOUNT：追尾を終了し，望遠鏡を静止

```
STOPMOUNT
```

望遠鏡の追尾動作（衛星追尾・恒星追尾）を終了し，望遠鏡を静止（仰角・方位角を固定）します．

#### CONFIGSPACETRACK：Space-Track.org のアカウント情報を設定・保存

```
CONFIGSPACETRACK ID=ユーザーID PASSWORD=パスワード
```

Space-Track.org のアカウント情報を保存し，衛星追尾時にダウンロードする 2 行軌道要素の取得元を Space-Track.org に変更します．
一度実行すると，アカウント情報はアプリ内に保存されるため，次回の起動以降はこのシーケンスを実行する必要はありません．
`example/space-track_setup.pws` も参照してください．

メニューバー > PWI4 Sequencer > Settings... からも，シーケンスを用いずに Space-Track.org のアカウント情報を設定・保存することができます．

例：Space-Track.org のユーザー ID が example@kyushu-u.ac.jp，パスワードが abcd1234 の場合

```
CONFIGSPACETRACK ID=example@kyushu-u.ac.jp PASSWORD=abcd1234
```

> ⚠ アカウント情報は，アプリのフォルダ内（`_internal/preferences`）に暗号化されずに保存されます．共用の PC で使う場合や，アプリのフォルダを他の人に渡す場合は注意してください．パスワードを書いたシーケンスファイルも，他の人に渡さないでください．

---

## 6. SharpCap 連携

ver 3.0.0 から，SharpCap と直接つないで，Plate Solve や撮像をシーケンスから実行できます．
連携は，設定するまで OFF です．OFF のままでも，ver 2.0.4 までと同じように使えます．

### 6.1 準備

SharpCap 側で，連携用の中継スクリプト `sharpcap_bridge.py`（0.8.1 以降）を実行しておく必要があります．中継スクリプトの入手・設定については，[お問い合わせ](#お問い合わせ) までご連絡ください．

1. SharpCap で中継スクリプト `sharpcap_bridge.py` を実行します．
2. SharpCap が別の PC で動いている場合は，SharpCap の Bridge ウィンドウで，PWI4 Sequencer を動かす PC を許可し，トークンをコピーします．
3. PWI4 Sequencer のメニューバー > PWI4 Sequencer > SharpCap link... を開きます．
4. `Connect to` で接続先を選びます．

   | 選択肢 | 内容 |
   |---|---|
   | `Off` | 連携しない |
   | `SharpCap on this PC` | 同じ PC の SharpCap とつなぐ．アドレスやトークンの入力は不要です |
   | `SharpCap on another PC` | 別の PC の SharpCap とつなぐ．`Address`（SharpCap が動いている PC のアドレス），`Port`，`Token` を入力します |

5. `Test connection` を押し，`Connected: ...` と表示されることを確認します．
6. `Save` を押します．

設定は Windows のユーザーアカウントごとに保存されます．別のアカウントで使う場合は，そのアカウントでも設定してください．

### 6.2 SharpCap 連携のシーケンス

#### SCSOLVEANDSYNC：Plate Solve をして，結果を PWI4 に同期

```
SCSOLVEANDSYNC [CONFIRM=YES|NO] [ONFAIL=ASK|SKIP|STOP]
```

SharpCap で Plate Solve を行い，結果を PWI4 に同期（ポインティングモデルに追加）します．
望遠鏡が恒星追尾をしている状態で実行してください．通常は `GOTORADEC` の直後に実行します．

- `CONFIRM=YES`（省略時）：同期する前に，Plate Solve の結果と望遠鏡の位置からのずれを確認ウィンドウに表示します．`OK` で同期し，`キャンセル` で同期せずに次へ進みます．
- `CONFIRM=NO`：確認せずに同期します．
- `ONFAIL=ASK`（省略時）：失敗したときに確認ウィンドウを表示します．`OK` でやり直し，`キャンセル` で同期せずに次へ進みます．
- `ONFAIL=SKIP`：失敗したら，同期せずに次へ進みます．
- `ONFAIL=STOP`：失敗したら，シーケンスを終了します．

次の場合は失敗として扱われ，同期されません．

- 望遠鏡が導入中，または追尾していない
- Plate Solve ができなかった，または 600 秒以内に終わらなかった
- Plate Solve の結果が，望遠鏡の位置から 5 度以上離れている
- Plate Solve の間に望遠鏡が動いた

SharpCap 連携が OFF の場合は，オプションは使われず，[7. SharpCap 連携を設定しない場合の Plate Solve](#7-sharpcap-連携を設定しない場合の-plate-solve) の手順になります．

例：Plate Solve をして，確認せずに同期．失敗したら次へ進む

```
SCSOLVEANDSYNC CONFIRM=NO ONFAIL=SKIP
```

#### SCLOADPROFILE：キャプチャプロファイルの読み込み

```
SCLOADPROFILE "プロファイル名"
```

SharpCap で開いているカメラのキャプチャプロファイルを読み込みます．SharpCap 連携が必要です．

例：キャプチャプロファイル Plate Solve を読み込む

```
SCLOADPROFILE "Plate Solve"
```

#### SHARPCAP ... END SHARPCAP：SharpCap の手順を実行

```
SHARPCAP [FROM=YYYY-MM-DDThh:mm:ss|ASAP|ENTER|ALT=dd.dddd] [TO=YYYY-MM-DDThh:mm:ss|ALT=dd.dddd]
    SharpCap のシーケンサーの手順（1 行に 1 つ）
END SHARPCAP
```

`SHARPCAP` の行から `END SHARPCAP` の行までに書いた手順を，SharpCap のシーケンサーに実行させます．SharpCap 連携が必要です．
手順は，SharpCap の Sequence Editor と同じ書き方で，1 行に 1 つずつ書きます．
次のシーケンスは，SharpCap の手順が終わるまで待機します．

**FROM：開始条件**（省略時は `ASAP`）

- 時刻：指定した時刻に開始します．
- `FROM=ASAP`：すぐに開始します．
- `FROM=ENTER`：確認ウィンドウで `OK` が押されたときに開始します．
- `FROM=ALT=dd.dddd`：望遠鏡の仰角が，指定した値（度）以上になったときに開始します．

**TO：終了条件**（省略時は，SharpCap の手順が終わるまで）

- 時刻：指定した時刻になったら，手順の途中でも SharpCap を止めて次へ進みます．
- `TO=ALT=dd.dddd`：望遠鏡の仰角が減少しているときに，指定した値（度）を下回ったら，手順の途中でも SharpCap を止めて次へ進みます．

**望遠鏡を動かす手順**

望遠鏡は SharpCap にはつながっていないため，次の 2 つの手順は PWI4 Sequencer が実行します．

| 手順 | 動作 |
|---|---|
| `MOUNT GOTO "RA=hh:mm:ss.s, DEC=+dd:mm:ss"` | `GOTORADEC`（J2000）と同じ |
| `MOUNT SOLVEANDSYNC` | `SCSOLVEANDSYNC CONFIRM=NO` と同じ（確認せずに同期） |

この 2 つは，SharpCap の他のブロック（繰り返しなど）の中には書けません．ただし，この 2 つだけを入れた `IGNORE ERRORS` ブロックは使えます．

例：すぐに撮像を開始し，SharpCap の手順が終わるまで待機

```
SHARPCAP
    SET EXPOSURE TO 0.5
    SET GAIN TO 56
    WAIT FOR FRAME
    CAPTURE 100 LIVE FRAMES
END SHARPCAP
```

例：人工天体を追尾しながら，望遠鏡の仰角が 15 度を下回るまで撮像

```
TRACKSAT 25544 FROM=ALT=20 TO=FALSE
SHARPCAP TO=ALT=15
    SET EXPOSURE TO 0.05
    SET GAIN TO 56
    WAIT FOR FRAME
    CAPTURE 3600 SECONDS LIVE FRAMES
END SHARPCAP
STOPMOUNT
```

### 6.3 注意

- `SHARPCAP` 及び `SCLOADPROFILE` は，SharpCap 連携が OFF のときは使えません．これらを含むシーケンスは開始されません．
- SharpCap の手順の途中でエラーが起きた場合，または SharpCap から 60 秒間応答がない場合は，エラーを表示して次のシーケンスへ移ります．
- `Stop runner` を押すと，このアプリが SharpCap で始めた手順や Plate Solve も止まります．
- 衛星を追尾しながら撮像するときは，`TRACKSAT` の `TO=FALSE` で追尾を続けたまま `SHARPCAP` に移り，最後に `STOPMOUNT` で追尾を終了します．`example/sharpcap_sequence.pws` を参照してください．

---

## 7. SharpCap 連携を設定しない場合の Plate Solve

SharpCap 連携が OFF の場合，`SCSOLVEANDSYNC` は，SharpCap でスクリプトを手動で実行する方法（ver 2.0.4 までと同じ）になります．
この方法は，SharpCap と PWI4 Sequencer が同じ PC で動いている場合に使えます．

例えば，以下のシーケンスを実行します．

```
GOTORADEC RA=19:16:13.3 DEC=-12:19:41 AT=ASAP
SCSOLVEANDSYNC
```

まず，1 行目のシーケンスに従い，望遠鏡が指定された赤道座標に導入されます．

```
-> RUNNING SEQUENCE GOTORADEC RA=19:16:13.3 DEC=-12:19:41 AT=ASAP
   Slewing to RA=19:16:13.3, DEC=-12:19:41 (J2000)
   Distance to target: 166122.3 x 46442.9 arcsec
   （中略）
   Distance to target: 2.0 x 0.1 arcsec
   Arrived at target
   Done
 □ DONE SEQUENCE GOTORADEC RA=19:16:13.3 DEC=-12:19:41 AT=ASAP
```

次に，2 行目のシーケンスが実行されると，下記の表示とともに確認ウィンドウが開きます．

```
-> RUNNING SEQUENCE SCSOLVEANDSYNC
 * Run plate solve script at SharpCap, then press OK :
```

1. SharpCap のメニューバー > Scripting > Run Script を選択します．
2. PWI4 Sequencer のフォルダにある `SharpCap sequence/solveonly.py` を開き，実行します．
3. SharpCap での処理がすべて完了したら，確認ウィンドウの `OK` を押します．
4. Plate Solve の結果が表示され，確認ウィンドウが開きます．

   ```
      Solved RA=19:16:13.3, DEC=-12:19:41
    * Do you really want to sync at this coordinate? :
   ```

5. Plate Solve の結果を確認し，この座標を PWI4 に同期する場合は `OK` を，しない場合は `キャンセル` を押します．

---

## 8. シーケンス作成例

### 8.1 人工天体の待ち伏せ

```
################################################################################
# EXAMPLE SEQUENCE FOR BULL'S EYE SEQUENCER (SATELLITE OBS WITH STAR TRACKING) #
# WRITTEN BY KIYOAKI OKUDAIRA AT 2025-07-20                                    #
################################################################################

CONNECTPWI4
GOTORADEC RA=20:47:55.0 DEC=+10:22:31.8 AT=2025-07-20T21:02:00
SCSOLVEANDSYNC
GOTORADEC RA=20:47:55.0 DEC=+10:22:31.8 AT=ASAP

GOTORADEC RA=20:48:12.5 DEC=+10:20:36.0 AT=2025-07-20T21:06:00
SCSOLVEANDSYNC
GOTORADEC RA=20:48:12.5 DEC=+10:20:36.0 AT=ASAP
```

### 8.2 人工天体の追尾

```
################################################################################
# EXAMPLE SEQUENCE FOR BULL'S EYE SEQUENCER (SATELLITE OBS WITH SAT TRACKING)  #
# WRITTEN BY KIYOAKI OKUDAIRA AT 2025-07-20                                    #
################################################################################

CONNECTPWI4
GOTORADEC RA=11:49:31.2 DEC=+37:10:10.9 AT=ASAP
SCSOLVEANDSYNC
TRACKSAT 25544 FROM=2025-07-19T21:00:27 TO=ALT=15

GOTORADEC RA=19:23:44.4 DEC=+81:33:10.5 AT=ASAP
SCSOLVEANDSYNC
TRACKSAT 25544 FROM=2025-07-19T21:24:13 TO=ALT=15
```

### 8.3 SharpCap 連携を使った人工天体の追尾撮像

`example/sharpcap_sequence.pws` と同じ内容です．星野で Plate Solve をしてから，人工天体を追尾しながら撮像します．

```
################################################################################
# EXAMPLE SEQUENCE WITH SHARPCAP LINK (ver 3.0.0 or later)                     #
# Plate solve on a star field, then capture a satellite while tracking it      #
################################################################################

CONNECTPWI4
SCLOADPROFILE "Plate Solve"
GOTORADEC RA=20:47:55.0 DEC=+10:22:31.8 AT=ASAP
SCSOLVEANDSYNC CONFIRM=YES ONFAIL=ASK
TRACKSAT 25544 FROM=ALT=20 TO=FALSE
SHARPCAP TO=ALT=15
    SET EXPOSURE TO 0.05
    SET GAIN TO 56
    WAIT FOR FRAME
    CAPTURE 3600 SECONDS LIVE FRAMES
END SHARPCAP
STOPMOUNT
```

1. PWI4 に接続します．
2. キャプチャプロファイル Plate Solve を読み込みます．
3. 星野に導入し，Plate Solve をして，確認のうえ同期します．
4. 人工天体（NORAD CAT ID 25544）の仰角が 20 度以上になったら追尾を開始し，追尾を続けたまま次へ進みます．
5. 露出時間とゲインを設定して撮像を開始し，望遠鏡の仰角が 15 度を下回ったら撮像を止めます．
6. 追尾を終了し，望遠鏡を静止させます．

---

## 9. アップデート

1. メニューバー > PWI4 Sequencer > Check for updates... を選択します．

   ![アップデートの確認](docs/manual/update_menu.png)

2. 使用可能なアップデートがある場合は，更新内容が表示されます．`OK` を選択します．

   ![アップデートの確認ウィンドウ](docs/manual/update_dialog.png)

> ⚠ アップデートが完了すると，自動で再起動されます．シーケンスの実行中にはアップデートしないでください．

Space-Track.org のアカウント情報と SharpCap 連携の設定は，アップデート後も引き継がれます．

（画面は ver 2.0.1 のものです．ver 3.0.0 では，メニューに SharpCap link... が加わっています．）

---

## 更新履歴

| 日付 | バージョン | 種別 | 内容 |
|---|---|---|---|
| 2025.07.08 | ver 1.0.0 | first coding | 初版リリース |
| 2025.07.10 | ver 1.0.1 | bugfix | SharpCap との連携 Plate Solve シーケンスにおいて，Plate Solve 失敗時に参照ファイルが見つからなかった場合にアプリがクラッシュする問題を修正 |
| 2025.07.19 | ver 1.0.2 | update | シャットダウンシーケンス及び指定仰角による望遠鏡の停止シーケンスを追加 |
| 2025.07.21 | ver 1.0.3 | bugfix | 構文エラー時に Syntax Error が正常に表示されない問題を修正 |
| 2025.07.29 | ver 1.0.4 | bugfix | SharpCap との連携 Plate Solve シーケンス実行時に，正常にキャッシュファイルが削除されず，正しい赤道座標が記録されない問題を修正 |
| 2026.03.23 | ver 1.0.5 | bugfix | 特定の文字コードのシーケンスファイルにおいて，シーケンス実行時にアプリがフリーズする問題を修正 |
| 2026.04.07 | ver 1.0.6 | bugfix | 負の値の赤緯座標への導入シーケンス時に，Syntax error が発生する問題を修正 |
| 2026.04.28 | ver 2.0.0 | update | シーケンス編集機能を追加及び UI の刷新 |
| 2026.05.04 | ver 2.0.1 | update | アップデート確認・実行機能の追加 |
| 2026.05.10 | ver 2.0.2 | bugfix | NORAD CAT ID の 6 桁化に伴う celestrak.org の仕様変更に対応 |
| 2026.06.18 | ver 2.0.3 | update | 人工天体追尾シーケンス `TRACKSAT` の追尾開始条件に人工天体の仰角を追加．SPICE Toolkit integration（BETA） |
| 2026.07.21 | ver 2.0.4 | bugfix | 人工天体の仰角を追尾開始条件に設定した場合に，特定の待機時間が経過すると SPICE kernel が overflow する問題を修正 |
| 2026.12.16 | ver 3.0.0 | update | SharpCap 連携を追加（`SHARPCAP ... END SHARPCAP`，`SCLOADPROFILE`，`SCSOLVEANDSYNC` の自動化） |

## 今後の予定

- MaxIm DL との連携
- Custom Path での衛星追尾
- PWI4 内蔵の Plate Solve 機能の活用

## お問い合わせ

奥平 清明 / Kiyoaki Okudaira

九州大学 花田研究室（宇宙機ダイナミクス分野） / IAU-CPS SatHub

メール：okudaira.kiyoaki.528[at]s.kyushu-u.ac.jp（[at] を @ に置き換えてください）

ホームページ：[kiyoaki.jp](https://kiyoaki.jp)

---

Copyright (c) 2026 Kiyoaki Okudaira - Kyushu University / IAU-CPS SatHub
