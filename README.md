# 三體 只移動星體，能否分辨共同場與同步分層場？ 完整推導與反例

如果只能移動三顆星，再量它們之間的距離，能判斷背後有幾個場嗎？

**三層接收同一訊號、從完全同步出發時，不能。** 兩層方程相減，星體的作用恰好消去。讓各層多感受一條對邊的伸縮後，改變形狀就能留下可讀取的歷史。即使看見這種差異，仍不能據此斷定有三層。

[閱讀 R5 研究短稿、實驗設計、完整數表與文獻](ThreeBody_R5_zh-TW.md) · [重算核心反例](verify.py)

本文討論可重置的無因次平面模型。下文補出短稿的中間推導。所有結果都以指定的觀測與運動方程為限，不涉及真實宇宙的維度，亦不求一般牛頓三體問題的解析解。

## 三體 R5 · [v1.0.0](https://github.com/infinitus01/three-body-field-identifiability/releases/tag/v1.0.0)

**MINGHUNG** · 2026-12-20（臺北） · [下載完整重播包](https://github.com/infinitus01/three-body-field-identifiability/archive/refs/tags/v1.0.0.zip) · [影片](ThreeBody_R5.mp4) · [詳細操作](README.txt) · [引用格式](CITATION.cff) · [Zenodo DOI](https://doi.org/10.5281/zenodo.25422595)

解壓縮後，先在資料夾中執行 `python -B check_files.py` 核對檔案。可直接用瀏覽器開啟 `ThreeBody_R5.html` 查看軌跡和等待實驗。若要重算全部數值，請用乾淨的 Python 3.12 環境，在同一目錄執行以下指令，並選用尚不存在的輸出目錄。

```bash
python -m pip install -r requirements.txt
python -B rerun.py replay
python -B compare_results.py replay
```

發版前，15 份 JSON 逐位元組吻合。不同平台的數值函式庫可能產生浮點差異。[重播說明](README.txt) 列有環境版本與獨立積分驗證方式。下方推導可搭配僅用 Python 標準函式庫的 `verify.py` 閱讀。

## 一、哪些不同的世界永遠分不開？

令 $W_1$ 為單場宇宙，$W_N$ 為有 $N>1$ 層的宇宙。觀測者可用的全部操作記作 $\mathcal U$，包括依先前讀數選擇下一步。$O(W,u)$ 是在世界 $W$ 執行 $u$ 時取得的整段取樣時間與排序邊長紀錄。

$$
\boxed{\begin{gathered}
W_1\ne W_N \\
\forall u\in\mathcal U,\quad O(W_1,u)=O(W_N,u)
\end{gathered}}
$$

第一行說兩種模型的內部結構不同。第二行是下述共同輸入條件的推論。只試有限多組動作，無法單憑零差距證明全稱命題。

取三顆星的位置為 $x_i$，第 $i$ 顆星對面的邊長為 $r_i$。定義

$$
R=\frac13\sum_{i=1}^3 r_i^2,\quad s=R/2.25-1,\quad
h_i=r_i^2/R,\quad \sum_i h_i=3.
$$

單場滿足 $\ddot q=\omega^2(s-q)$。對任意有限層數，令 $\bar q=N^{-1}\sum_i q_i$，每層都接收 $s(t)$，並遵循

$$
\ddot q_i=\omega^2(s-q_i)-K(q_i-\bar q).
$$

先平均，再從每層減去平均。由 $\sum_i(q_i-\bar q)=0$，得到

$$
\ddot{\bar q}=\omega^2(s-\bar q),\qquad
\ddot z_i+(\omega^2+K)z_i=0,\qquad z_i=q_i-\bar q.
$$

設 $\nu=\sqrt{\omega^2+K}>0$。任意星體操作下，差值的解均為

$$
z_i(t)=z_i(0)\cos(\nu t)+\dot z_i(0)\frac{\sin(\nu t)}{\nu}.
$$

若各層場值及變化率相同，兩個係數皆為零，故每一層都沿平均模式演化。再令共同初值與單場相同。只要同步時每顆星受到的場力與單場一致，星體初態和控制規則也相同，解的唯一性就保證兩種世界的軌跡逐點一致，直到碰撞或解終止。這包括從各層任選一層供各顆星讀取的情形。

自適應操作也不能破解這個限制。第一步的觀測相同，策略就會選出同樣的第二步，後續依此類推。隨機策略固定同一串亂數後，論證相同，因而觀測分布相同。原規則下，$K=0$ 也可維持完全同步，故連 $K$ 是否為零都無法從這些觀測判定。

## 二、怎樣只移動星體、又只改變形狀？

取一拍的長度為 $\tau$，時間比例 $u=t/\tau$，定義 $g(u)=\sin^4(\pi u)$。固定 $R=2.25$，令 $h_i=h_i^0+f_i g(u)$，其中 $\sum_i f_i=0$。因 $g,g',g''$ 在兩端都為零，正、反形變可以銜接相同的星體位置及速度。

三角形面積 $A$ 滿足

$$
16 A^2=2\sum_{i<j}r_i^2r_j^2-\sum_i r_i^4
=R^2\left(9-2\sum_i h_i^2\right)
=R^2\left(3-2\lVert h-\mathbf 1\rVert^2\right).
$$

保持各分量為正，並使 $\lVert h-\mathbf 1\rVert^2<1.5$，就能生成非退化三角形。由於 $g\in[0,1]$，只需核對線段兩端都落在這個凸區域內。給定三條邊後，可將兩頂點放在 $(0,0)$ 和 $(r_3,0)$，第三點橫座標為 $(r_3^2+r_2^2-r_1^2)/(2r_3)$，再由邊長求縱座標並置中旋轉。

## 三、局部接收的反例

現在**改變接收規則**，三層分別接收 $s+\epsilon\dot h_i$。這不違反第一節，因為共同輸入假設已被移除。由 $\sum_i\dot h_i=0$，平均模式不變，差值則滿足

$$
\ddot z_i+\nu^2 z_i=\omega^2\epsilon\dot h_i.
$$

從靜止場出發，令 $G(t)=g(t/\tau)$。一拍後，零初值受迫振子的解為

$$
z_i(\tau)=\frac{\omega^2\epsilon f_i}{\nu}
\int_0^\tau\sin[\nu(\tau-t)]G'(t)\,dt,
$$

$$
\dot z_i(\tau)=\omega^2\epsilon f_i
\int_0^\tau\cos[\nu(\tau-t)]G'(t)\,dt.
$$

取 $\tau=\pi/\nu$。第一個積分中，核函數關於半拍對稱，$G'$ 反對稱，所以 $z_i(\tau)=0$。第二個積分以分部積分求得

$$
\int_0^\tau -\cos(\nu t)G'(t)\,dt
=-\nu\int_0^\tau\sin^5(\nu t)\,dt=-\frac{16}{15}.
$$

每拍的齊次演化將狀態變號。四拍依序取 $f,-f,f,-f$，於是

$$
z_i(4\tau)=0,\qquad \dot z_i(4\tau)=\frac{64}{15}\omega^2\epsilon f_i.
$$

相反歷史得到完全相反的變化率。取短稿中的 $\omega=\pi/0.8$、$K=5$、$\epsilon=0.12$，則 $\tau\approx0.6951981993$。搜尋器只看邊長，選到 $0.6951981982$。兩者非常接近，下一節說明為什麼這個對應未必成立。

### 星體如何把隱藏差異傳到邊長？

釋放後的加速度為牛頓項加上 $-\beta q_i(x_i-\bar x)$，其中 $\beta=0.8$。相同位置、速度、質量及場值給出相同加速度。對兩段歷史作差，令 $X_i=x_i-\bar x$，$p_i=\dot q_i$，則釋放瞬間

$$
\Delta\dot a_i=-\beta X_i\Delta p_i,
\qquad
\Delta\left(\frac{d^3}{dt^3}\lVert x_i-x_j\rVert^2\right)
=-2\beta(x_i-x_j)\cdot(X_i\Delta p_i-X_j\Delta p_j).
$$

只要有一條邊的右式非零，且初始三邊互異，最早期的排序邊長就能在三次項分開。這給出一個可由幾何和脈衝直接檢查的充分條件。固定不變的均方邊長也讓原規則的兩段準備歷史具有完全相同的共同輸入。

## 四、強烈分岔不保證量到正確的頻率

| 模型真值 $K$ | 程式選出的每拍時長 | 把拍長當半週期所得 $K$ | 加入等待後 |
|---:|---:|---:|---:|
| 0 | 0.800000 | 0.000000 | 0.000000 |
| 3.6 | 1.080492 | −6.967365 | 3.600000 |
| 5 | 0.695198 | 5.000000 | 5.000000 |
| 7.2 | 0.990793 | −5.367365 | 7.200000 |
| 14 | 0.933612 | −4.098111 | 14.000000 |

在 $K=3.6$ 的例子，程式選到「正正反反」，拍長為真正半週期的 1.5 倍。直接套用半週期公式就會得到負的耦合估計。另一個獨立反例是 $K=0$ 時，局部感應本身仍可讓相反歷史分岔。

### 增加等待時間

先做大小或形變脈衝，再讓三角形保持原形與大小、等速旋轉，改變等待時間，對齊各次放手方位與速度。此時刻意允許加速度不同。設 $Q_{ij}=\lVert x_i-x_j\rVert^2$，由

$$
\ddot Q_{ij}=2\lVert v_i-v_j\rVert^2+2(x_i-x_j)\cdot(a_i-a_j)
$$

可得兩段相反歷史的差

$$
\Delta\ddot Q_{ij}=-2\beta(x_i-x_j)\cdot(X_i\Delta q_i-X_j\Delta q_j).
$$

固定釋放幾何後，這是場值差的線性讀出。等待時 $s=\dot h_i=0$，所以純大小模式以 $\omega$ 演化，純形狀模式以 $\nu$ 演化。只要量測方向沒有把訊號消掉，每個模式的三邊曲率差向量都可寫為

$$
Y_j=A\cos(\Omega j\Delta)+B\sin(\Omega j\Delta).
$$

相鄰兩項相加，得到 $Y_{j-1}+Y_{j+1}=2cY_j$，其中 $c=\cos(\Omega\Delta)$。九次等待、七組內部索引的最小平方法給出

$$
\widehat c=\frac{\sum_{j=1}^{7}Y_j\cdot(Y_{j-1}+Y_{j+1})}
{2\sum_{j=1}^{7}\lVert Y_j\rVert^2},\qquad
\widehat\Omega=\frac{\arccos(\widehat c)}{\Delta}.
$$

先驗限制 $0<\Omega\Delta<\pi$ 選定頻率分支。若無此條件，$\Omega$ 和 $2\pi/\Delta-\Omega$ 可以對應同一組樣本。分母為零或訊號太弱時，應回報無法估計。兩個模式均可讀取、且符合上述方程時，才可使用

$$
\boxed{\widehat K=\widehat\nu^2-\widehat\omega^2}.
$$

## 五、重算與適用範圍

下載 [verify.py](verify.py) 後執行 `python verify.py`，只需 Python 3 標準函式庫。這個小型驗算重算四拍積分、邊長分岔、錯誤拍長和等待法，便於核對推導。研究短稿另列原始搜尋、獨立數值積分、32 組留出驗證及含噪反例。這些統計來自完整模擬，小型驗算僅重現其數學機制。

**可辨認某個響應，不足以唯一認定其物理載體或層數。** 尤其在共同輸入的原規則下，增加實驗次數也不能打破已證明的觀測等價。若換成不同阻尼、非線性接收或多個混合頻率，應另行檢查估計式成立的條件。

[研究短稿與三篇相關文獻](ThreeBody_R5_zh-TW.md)

## 引用與授權

MINGHUNG（2026）。《三體 只移動星體，能否分辨共同場與同步分層場？ 完整推導與反例》[研究軟體與資料，v1.0.0]。Zenodo。[https://doi.org/10.5281/zenodo.25422595](https://doi.org/10.5281/zenodo.25422595) · [GitHub 發行版本](https://github.com/infinitus01/three-body-field-identifiability/releases/tag/v1.0.0)。

[程式採 MIT](LICENSE)，[文章、圖表、影片與資料採 CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。詳見[授權範圍](LICENSING.md)。
