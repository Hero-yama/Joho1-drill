# 情報Ⅰ 毎日ドリル
共通テスト「情報Ⅰ」対策の毎日ドリル（スマホ向けWebアプリ）。
- 公開用ファイル: index.html / manifest.json / sw.js / icon-*.png
- 問題の元データ: questions_src.py、画面の元データ: template.html
- 変更したら `python -I build.py` で index.html・questions.json・sw.js の VERSION を再生成し、すべて公開する

## 問題を足すときの決まり
- 番号は学習記録と結び付いている。既存の番号は変えず、新しい番号を付ける
- 正解だけにかっこ書きを付けない（build.py が検査する）
- 誤答に、正解の一種や別名を入れない
