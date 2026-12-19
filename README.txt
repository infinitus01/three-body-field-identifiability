三體 R5　只移動星體，能否分辨共同場與同步分層場？
=================================================

v1.0.0 · MINGHUNG · 2026-12-20（臺北）
README.md 收錄推導，研究短稿含「受限操作下的觀測等價」公式。
引用請見 CITATION.cff。程式採 MIT，文章、圖表、影片與資料採 CC BY 4.0，詳見 LICENSING.md。

先看 ThreeBody_R5.mp4 或離線瀏覽 ThreeBody_R5.html（需要 JavaScript）。
ThreeBody_R5_zh-TW.md 為可獨立閱讀的繁體中文研究短稿，含數據、證明、失敗案例與文獻。
三者皆收在壓縮檔。影片比較同一歷史在不同模型的軌跡，報告另比較同一模型中的相反歷史。

重播
----
在解壓後的此目錄執行。主機驗證環境為 Python 3.12.16、NumPy 2.3.5、SciPy 1.17.0。
Windows 可改用 py -3.12 取代 python。replay 必須為新目錄。

python -B check_files.py
python -m pip install -r requirements.txt
python -B rerun.py replay
python -B compare_results.py replay
python -B page.py replay replay.html

compare_results.py 逐位元組比對 15 份 JSON，列出缺件、多出或不符的檔名。跨平台 BLAS、取樣浮點篩選、換行與版本可能有差異。
如要只驗證封存數值，可直接使用獨立驗算器。

python -B verify_ind.py results/reference.json independent_check.json

選用的畫面重建及檢查
--------------------
node check_page.js ThreeBody_R5.html
python -B film.py results/movie.json R5_render.mp4

Node.js 測試頁面資料計算與互動邏輯，不含瀏覽器排版。
重製影片另需 Pillow、FFmpeg（libx264）、Noto Sans CJK TTC、DejaVu Sans Mono。
字型路徑可由 CJK、CJK_B、MONO 環境變數提供。影片只在改規則的軌道圖放大位置差兩倍，數據照原值。

內容
----
r4.py 與 R4 的 world.py 原檔相同。lab.py 提供星體操作、準備與釋放。
scout.py 只有排序邊長資料，負責自選時長和歷史。pilot.py 在三種模型執行同一程序。
main.py 處理探索、壓力測試、96 組新三角形和理論拍長對照。
verify_ind.py 單獨以 DOP853 計算準備與放手段，沒有匯入主求解器。
sweep.py 測額外 K、感應係數與兩方向響應。wait_test.py 是失敗後發展的等待法。
confirm.py 固定操作驗證 32 組新參數，late.py 比較同一雜訊讀值的兩種方法。
page.py + page.tpl 生成互動頁，film.py 從密集軌跡繪製影片。

results 下的檔案
plan.json、lock.json、holdout_plan.json    設定、程式雜湊、固定的操作與驗收
search.json、stress.json、test.json          搜尋、512 段混合運動、96 組留出
movie.json                                 示範軌跡
reference.json、check.json                  628 次主驗算的輸入和結果
couplings.json、rank.json、sensitivity.json 追加掃描
wait.json、holdout.json、late.json           等待測試、獨立參數與事後抗噪測試

原規則嚴格結論以方程相減為準。所有能看到形狀訊號的結果都需要改變場的接收規則。
未對實際天體或物理空間維度提出推論。所有時間和係數皆為無因次。
