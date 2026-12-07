# Nishifukuta-app

名古屋市港区・西福田あたりを舞台にした RPG のためのマップです。いまはマップだけを作っています。

- **マップ本体**: `index.html`（ブラウザで開くだけで動きます）
- **資料**: `docs/`
  - [指示まとめ.md](docs/指示まとめ.md) … マップのルール（道・川・家の決まりごと）
  - [調査メモ.md](docs/調査メモ.md) … 調べたこと（大通り・川・町名・目じるしの本物の位置・出典）
  - [作業の記録.md](docs/作業の記録.md) … これまでの流れと、いまの状態
  - [マップの仕組み.md](docs/マップの仕組み.md) … `index.html` の中身の説明
  - [作り方.md](docs/作り方.md) … 変換プログラムの使い方と、元データの中身

## 操作

十字キーか矢印キー・WASD で歩く。B を押しながら（Shift）で走る、A（Z）で拡大・縮小。右の全体地図をタップすると、その近くへ移動します。

## マップの決まりごと

- 道はほぼ格子。大通りは幅5マス、ふつうの道は幅2マス（1マス = 4.4m）
- 水は福田川と戸田川だけ
- 家は2×2マスで、道に面した所だけ（いまは仮の配置）

## 作り直し

```
cd プログラム
pip install numpy scipy pillow
python run_all.py --html
```

## 地図データ

元データは OpenStreetMap のものです（ODbL ライセンス）。
© OpenStreetMap contributors — https://www.openstreetmap.org/copyright
