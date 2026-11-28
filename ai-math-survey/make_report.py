import json, glob, os, re, html
B = os.path.dirname(os.path.abspath(__file__))
def J(p):
    try: return json.load(open(os.path.join(B, p)))
    except Exception: return None
A000055 = {24:39299897,25:104636890,26:279793450,27:751065460,28:2023443032,29:5469566585,30:14830871802,31:40330829030,32:109972410221}
secs = {}
for line in open(os.path.join(B,'erdos993/results/runlog.txt')):
    m = re.match(r'N=(\d+) seconds=(\d+)', line)
    if m: secs[int(m.group(1))] = int(m.group(2))
rows = []
maxN = 0
for N in range(24, 33):
    r = J(f'erdos993/results/check_{N}.json')
    if not r: continue
    maxN = N if r['distinct_nonunimodal'] == 0 else maxN
    nlc = r['distinct_non_logconcave']
    rows.append(f"<tr><td>{N}</td><td>{A000055.get(N,'?'):,}</td><td>{r['checks']:,}</td><td>{secs.get(N,'&lt;5')}</td>"
                f"<td class='ok'>{r['distinct_nonunimodal']}</td><td>{nlc}</td></tr>")
brute = []
for N in (26, 27):
    r = J(f'erdos993/results/brute_{N}.json')
    if r: brute.append(f"<tr><td>{N}</td><td>{r['trees']:,}</td><td>{A000055[N]:,}</td><td>{'✓' if r['trees']==A000055[N] else '✗'}</td><td>{r['nonunimodal_trees']}</td><td>{r['non_logconcave_trees']}</td><td>{r['distinct_non_lc_polys']}</td></tr>")
c26 = J('erdos993/results/check_26.json')
nlc26 = '<br>'.join(str(p) for p in c26['non_logconcave_polys']) if c26 else ''
resh = J('spinchain/reshetikhin_results.json') or []
lc = J('spinchain/local_charge_results.json') or {}
schur = J('sat_constructions/schur_results.json') or []
resh_rows = ''.join(f"<tr><td>{html.escape(r['family'])}</td><td><code>{html.escape(', '.join(r.get('groebner_basis', ['（恆成立）'])))}</code></td><td>{html.escape(json.dumps(r.get('integrable_locus','全部')))}</td></tr>" for r in resh)
lc_rows = ''.join(f"<tr><td>{html.escape(k)}</td><td>{v['L6 (genuine3_rank, nullity)'][0]}</td><td>{v['L7'][0]}</td><td>{'有 3-local 守恆量' if v['L7'][0]>0 else '無'}</td></tr>" for k,v in lc.items())
schur_rows = ''.join(f"<tr><td>{'weak ' if s['weak'] else ''}Schur, k={s['k']}, n={s['n']}</td><td>{'SAT（找到構造）' if s['sat'] else 'UNSAT'}</td><td>{s['seconds']}</td><td>{'✓ 獨立驗證' if s.get('independently_verified') else '（僅 solver 判定，未檢查 DRAT 證明）'}</td></tr>" for s in schur)
schur_cert = next((s['partition'] for s in schur if s['n']==44), [])

SHORT = [
 # rank, name, link, type, why, feas, tools, status
 ("Erdős 問題中「可有限計算判定」的 46 題（decidable / falsifiable / verifiable）", "https://github.com/teorth/erdosproblems", "窮舉 / 反例搜尋", "資料庫已標記這些題目「若為假（或真）可由有限計算證明」，正是電腦最擅長的形式；例如 #993 樹的單峰性。", "高", "C/C++、SAT、nauty、雲端 CPU", "本次已動手 #993"),
 ("OEIS 猜想 → Lean 證明（OEIS Open 基準）", "https://arxiv.org/abs/2605.22763", "形式化證明", "AlphaProof Nexus 證了 492 題中的 44 題，剩下約 450 題都有 Lean 陳述，對錯由編譯器判定，沒有人工審核負擔。注意：自動形式化可能把題目寫錯。", "中高", "Lean 4 + Mathlib、LLM prover、GPU/API 額度", "未動手（本機無 Lean）"),
 ("Equational Theories 後續／有限 magma 搜尋", "https://arxiv.org/abs/2512.07087", "自動定理證明 + 有限模型", "主計畫（4694 條律、2200 萬條蘊含）已完成；擴充到更長的律或剩餘的難邊（如 677⇒255）適合 Vampire / Mace4 / SAT。", "中高", "Vampire、Mace4、Lean", "未動手"),
 ("可積自旋鏈的分類（spin-1、長程、非 difference-form）", "https://arxiv.org/abs/1904.12005", "符號計算", "可積性 ⇔ 存在高階局部守恆量，變成參數上的多項式方程組，可用 Gröbner basis 和線性代數系統性掃描。", "中高", "SymPy / Mathematica / Singular、數值對角化", "本次已動手（spin-½ 重現）"),
 ("Ramsey／van der Waerden／Schur 型數的下界構造", "https://arxiv.org/abs/2603.09172", "構造搜尋（SAT + LLM 引導）", "AlphaEvolve 在 2026 年把 R(3,13) 等下界各推高 1；構造型下界一找到就能立刻驗證。不過紀錄已被大量算力壓過，要打破很難。", "中", "CaDiCaL / Kissat、OpenEvolve", "本次跑了 Schur 管線示範"),
 ("AlphaEvolve 67 題清單中的構造型不等式（自相關、packing、Kakeya 型）", "https://arxiv.org/abs/2511.02864", "優化 / 程式演化", "目標函數明確、可以數值評分，適合開源 OpenEvolve＋LLM 迭代。", "中", "OpenEvolve、numpy、LLM API", "未動手"),
 ("Formal Conjectures 的 1029 個開放陳述", "https://github.com/google-deepmind/formal-conjectures", "形式化證明 / 找錯", "大部分很難；但「陳述寫錯、特例、已在文獻解決」這類低垂果實很多，也有實質價值。", "中（找錯）／低（真證明）", "Lean 4 + Mathlib", "未動手"),
 ("Kourovka 筆記（群論開放問題）", "https://arxiv.org/abs/1401.0300", "小群反例搜尋 + LLM 證明", "Maidenhead 計畫已登記 24 個 AI 協助的解答；很多題可以先用 GAP 在小群上找反例。", "中", "GAP、Magma、LLM", "未動手"),
 ("Erdős 題目的文獻比對（找出其實早已解決的題目）", "https://github.com/teorth/erdosproblems/wiki/AI-contributions-to-Erd%C5%91s-problems", "LLM 文獻搜尋", "Tao 的 wiki 顯示，很多「AI 解出」的題目其實文獻早有答案，所以系統性比對本身就是貢獻。", "中", "LLM + 搜尋", "未動手"),
 ("Feynman 積分 IBP 化簡的 ML 加速、symbol bootstrap", "https://arxiv.org/abs/2502.09544", "符號計算 + 搜尋", "化簡順序與 seeding 的選擇是組合搜尋，有 ML 加速的先例；但需要專業工具鏈。", "中低", "Kira / FIRE / LiteRed、FORM", "未動手"),
 ("Conformal bootstrap 數值界", "https://github.com/davidsd/sdpb", "半正定規劃", "SDPB 管線成熟，掃參數空間可以自動化；新結果要大量算力和物理判斷。", "中低", "SDPB、HPC", "未動手"),
 ("Erdős #364/#366 連續 powerful number", "https://github.com/teorth/erdosproblems", "數論搜尋", "「verifiable」類：如果存在就能找到，但前人已經搜到極大範圍，邊際價值低。", "低", "GMP、Pell 方程搜尋", "未動手"),
]
short_rows = ''.join(f"<tr><td>{i+1}</td><td><a href='{l}'>{html.escape(n)}</a></td><td>{t}</td><td>{html.escape(w)}</td><td><b>{f}</b></td><td>{html.escape(tl)}</td><td>{st}</td></tr>" for i,(n,l,t,w,f,tl,st) in enumerate(SHORT))

H = r"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8"><title>AI 可自動化的數學／物理問題：盤點與實作</title>
<script>window.MathJax={tex:{inlineMath:[['$','$']]}};</script>
<script async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml.js"></script>
<style>
body{font-family:-apple-system,"PingFang TC","Noto Sans TC",sans-serif;max-width:1100px;margin:2em auto;padding:0 1em;line-height:1.65;color:#1d1d1f;background:#fafafa}
h1{font-size:1.8em;border-bottom:3px solid #2b5797;padding-bottom:.3em} h2{color:#2b5797;margin-top:2em;border-bottom:1px solid #ccd} h3{color:#333}
table{border-collapse:collapse;width:100%;margin:1em 0;font-size:.92em;background:#fff} th,td{border:1px solid #d0d4dc;padding:6px 8px;vertical-align:top} th{background:#eef2f8}
.ok{color:#0a7a2f;font-weight:bold} .box{background:#fff;border-left:5px solid #2b5797;padding:.8em 1.2em;margin:1em 0}
.warn{border-left-color:#c77700;background:#fffaf0} .good{border-left-color:#0a7a2f;background:#f3fbf5}
code{background:#eef;padding:1px 4px;border-radius:3px;font-size:.9em} .tag{display:inline-block;padding:1px 8px;border-radius:10px;font-size:.8em;color:#fff}
.v{background:#0a7a2f} .h{background:#c77700} .r{background:#666} small{color:#666}
</style></head><body>
<h1>AI 可自動化處理的數學／理論物理問題：盤點與實作報告</h1>
<p><small>2026-11-28 ・ 工作目錄 <code>ai-math-survey/</code> ・ 機器：12 核 Mac mini、32 GB RAM（本機沒有 Lean / Mathematica，Python 套件裝在 venv）</small></p>

<div class="box good"><b>重點摘要</b><ul>
<li>以 2026 年的情況來說，最適合 AI 自動化的是兩類問題：<b>能用有限計算判定的題目</b>，以及<b>對錯可由機器檢查的題目</b>（Lean 證明、構造型下界）。光是 Erdős 資料庫就有 46 題被標成「可由有限計算判定／證偽」。</li>
<li><b>實作一（主力）Erdős #993：樹的獨立集序列單峰性猜想</b>。我寫了一個以「質心＋最大分支」分解、並對獨立多項式去重的精確演算法，用 C++ 12 執行緒窮舉。<b>所有頂點數 ≤ @@maxN@@ 的樹都通過單峰性檢查</b><span class="tag v">已驗證計算</span>。文獻目前回報驗證到 29（主要來源未確認）。另外統計了非 log-concave 的多項式：26 頂點有 2 個，與 Kadrawi–Levit 等人的結果相符。</li>
<li><b>實作二</b>：spin-½ 最近鄰自旋鏈的可積性做精確符號篩選（Reshetikhin 條件 → Gröbner basis），再用與規範選擇無關的局部守恆量數值測試交叉驗證，<span class="tag r">重現已知結果</span>。過程中發現 Reshetikhin 固定形式在「外場與 H 對易」時會誤判，第二個測試補上了這個盲點。</li>
<li><b>實作三</b>：SAT 構造管線示範，重現 Schur 數 S(4)=44 與 weak Schur WS(4)≥66，構造都經過獨立驗證，<span class="tag r">重現已知結果</span>。</li>
<li><b>沒有宣稱任何開放問題已解決。</b> #993 的結果是把有限範圍的驗證往前推，<b>不是證明</b>。</li>
</ul></div>

<h2>1. 2025–2026 現況盤點</h2>
<table><tr><th>來源</th><th>規模／現況（2026 年底）</th><th>AI 已做到的程度</th></tr>
<tr><td><a href="https://github.com/teorth/erdosproblems">Erdős problems 資料庫</a>（Bloom 網站＋Tao 的 GitHub）</td><td>共 1221 題：已證明 339、已否證 144、其他方式解決 104、完全開放 570。另有 8 題 decidable、29 題 falsifiable、9 題 verifiable。2026-10 起網站不再顯示解題計分板。</td><td>#728 是第一個大致由 AI 自主解決的題目（Harmonic Aristotle，2026-01，含 Lean 證明）；#1196 由 GPT-5.4 Pro 解出；DeepMind 的 agent 自主解了 353 題中的 9 題；OpenAI 宣稱 unit distance 猜想有反例。詳見 <a href="https://github.com/teorth/erdosproblems/wiki/AI-contributions-to-Erd%C5%91s-problems">Tao 的 AI 貢獻 wiki</a>、<a href="https://www.quantamagazine.org/why-the-legendary-erdos-problems-are-falling-to-ai-20260803/">Quanta 報導</a>。</td></tr>
<tr><td><a href="https://github.com/google-deepmind/formal-conjectures">DeepMind Formal Conjectures</a></td><td>2615 個 Lean 4 陳述，其中 1029 個是開放猜想（<a href="https://arxiv.org/abs/2605.13171">arXiv:2605.13171</a>）</td><td>DeepMind 的 prover agent 掃過整個 repo，解了數個開放題。</td></tr>
<tr><td>OEIS 猜想</td><td>OEIS Open 基準：492 題（<a href="https://arxiv.org/abs/2605.22763">arXiv:2605.22763</a>、<a href="https://arxiv.org/pdf/2608.11941">2608.11941</a>）</td><td>AlphaProof Nexus 證了 44/492，全部經 Lean 檢查；SeqFan 社群指出有自動形式化寫錯題目的案例。</td></tr>
<tr><td><a href="https://arxiv.org/abs/2512.07087">Equational Theories Project</a></td><td>4694 條律、22,028,942 條蘊含全部判定（2025-04 完成）</td><td>主要靠 ATP（Vampire 等）而不是 LLM；<a href="https://arxiv.org/abs/2508.15856">Vampire 實驗</a>。</td></tr>
<tr><td>Kourovka 筆記（群論）</td><td>第 21 版（2026）</td><td>Maidenhead 計畫登記 24 個解答、其中 12 個已被接受；DeepMind AI Co-Mathematician 解了 21.10（<a href="https://arxiv.org/abs/2605.06651">2605.06651</a>）；Aristotle 解了 8 題並形式化（<a href="https://arxiv.org/pdf/2607.17477">2607.17477</a>）。</td></tr>
<tr><td>構造搜尋（AlphaEvolve／FunSearch）</td><td>67 題試驗（<a href="https://arxiv.org/abs/2511.02864">Georgiev–Gómez-Serrano–Tao–Wagner</a>）</td><td>很多題追平或改進紀錄；2026 年 Ramsey 下界改進：R(3,13)≥61、R(4,13)≥139 等（<a href="https://arxiv.org/abs/2603.09172">2603.09172</a>）；SAT 方面有 R(3,3,3,3)≤60（<a href="https://arxiv.org/pdf/2610.36648">2610.36648</a>）。</td></tr>
<tr><td>理論物理</td><td>以 agent 與基準測試為主</td><td>Solver Agent（F-theory，<a href="https://arxiv.org/pdf/2609.35958">2609.35958</a>）、TheoPhysEval（<a href="https://arxiv.org/pdf/2610.16733">2610.16733</a>）、Agentic Diagrammatica（2603.26990）、ML 加速 IBP 化簡（<a href="https://arxiv.org/abs/2502.09544">2502.09544</a>）。目前的結論是 LLM 能處理 QFT 計算，但仍有落差（<a href="https://arxiv.org/pdf/2610.33134">2610.33134</a>）。</td></tr>
</table>
<div class="box warn"><b>避免重複做</b>：#728、#1196、#146/#180/#183、unit distance、OEIS 那 44 題、Kourovka 21.10 都已被 AI 處理過，不列入候選。另外 Tao 提醒有<b>倖存者偏差</b>：公開的多半是成功案例。</div>

<h2>2. 排序清單（依「AI／算力適配度 × 本機可行性」）</h2>
<table><tr><th>#</th><th>問題</th><th>類型</th><th>為何適合 AI／計算</th><th>可行性</th><th>所需工具</th><th>狀態</th></tr>@@short_rows@@</table>

<h2>3. 實作一：Erdős #993 — 樹的獨立集序列是否單峰？</h2>
<p><b>問題</b>（Alavi–Malde–Schwenk–Erdős 1987）：設 $i_k(T)$ 是樹 $T$ 中大小為 $k$ 的獨立集個數，問 $i_0,i_1,\dots,i_\alpha$ 是否一定<b>單峰</b>（先不減、後不增）。猜想至今未解；更強的 log-concavity 從 26 頂點開始會失敗（<a href="https://arxiv.org/abs/2305.01784">Kadrawi–Levit</a>），也有 AI 搜尋的相關工作（<a href="https://arxiv.org/abs/2510.18826">Ramos–Sun，PatternBoost</a>）。已知的窮舉範圍：log-concave ≤25（Radcliffe）、≤26（Kadrawi–Levit–Yosef–Mizrachi）；<a href="https://arxiv.org/html/2603.03025">Hibi–Kara–Vien 2026</a> 引用「單峰性已驗證到 29 頂點」，但沒有找到原始來源。</p>
<h3>方法（精確，不必逐棵列舉）</h3>
<p>有根樹記 $A_T$＝包含根的獨立集多項式、$B_T$＝不含根的。若根的子樹為 $T_1..T_k$，則 $A_T=x\prod B_{T_i}$、$B_T=\prod(A_{T_i}+B_{T_i})$，所以樹的多項式只取決於子樹的 $(A,B)$ 對，<b>只需保留不同的多項式對</b>。每棵 $N$ 頂點的樹都可以在<b>質心</b>處取根，此時每個分支 $\le\lfloor N/2\rfloor$。設最大分支大小為 $j$，則
$I(T)=x\,Q\,B_R+P\,(A_R+B_R)$，其中 $(A_R,B_R)$ 來自大小 $j$ 的有根樹集合 $S_j$，$(P,Q)$ 來自「總大小 $N-1-j$、每個分量 $\le j$」的有根森林集合 $G_j$。Python 精確預算 $S_j,G_j$（整數係數、去重），C++ 用 12 執行緒、64 位元整數（log-concavity 判斷用 128 位元）檢查所有組合，<code>checks</code> 是實際檢查的組合數。</p>
<h3>正確性檢查（三重）</h3>
<ol>
<li>全 DP（<code>indpoly_dp.py</code>）與 networkx 暴力列舉比對：n=2..14 的「相異多項式集合」完全相等。</li>
<li>C++ 質心法收集到的相異多項式數，與全 DP 一致：n=14、16、18 分別是 2583、15443、98008。</li>
<li>另寫一個完全獨立的 C++ 暴力版（WROM 逐棵列舉＋樹 DP，<code>brute993.cpp</code>）：樹的數量對上 OEIS A000055；非 log-concave 的結果與主程式交叉比對（見下表）。文獻吻合：26 頂點恰有 2 個非 log-concave 多項式，對應 Kadrawi 等人的兩棵樹；27 頂點為 0，也與 Ramos–Sun「在 27、29 找不到反例」一致。</li>
</ol>
<h3>結果</h3>
<table><tr><th>N</th><th>樹的總數（A000055）</th><th>檢查組合數</th><th>秒</th><th>非單峰（相異多項式）</th><th>非 log-concave（相異多項式）</th></tr>@@rows@@</table>
<table><tr><th>暴力驗證 N</th><th>列舉到的樹</th><th>A000055</th><th>數量相符</th><th>非單峰樹</th><th>非 LC 樹</th><th>相異非 LC 多項式</th></tr>@@brute@@</table>
<p>26 頂點的兩個非 log-concave 多項式（係數 $i_0..i_\alpha$）：<br><code>@@nlc26@@</code></p>
<div class="box good"><b>結論</b> <span class="tag v">已驗證計算</span>：所有 $N\le @@maxN@@$ 頂點的樹，獨立集序列都是單峰的。這把有限範圍的驗證推到 @@maxN@@（文獻回報為 29）。有一個小觀察：29 頂點<b>確實存在</b>非 log-concave 的樹（窮舉得到 7 個相異多項式），而 Ramos–Sun 的啟發式搜尋在 29 頂點沒找到。<br><b>限制</b>：這只是有限範圍的證據，不是證明；程式本身沒有形式化驗證（沒有 Lean 證書）；而且 Galvin–Bencs 等人認為，若反例存在，大概會出現在遠超窮舉能力的頂點數。<br>程式碼：<code>erdos993/indpoly_dp.py</code>、<code>precompute.py</code>、<code>check993.cpp</code>、<code>brute993.cpp</code>；結果：<code>erdos993/results/*.json</code>、<code>runlog.txt</code>。</div>

<h2>4. 實作二：spin-½ 最近鄰自旋鏈的可積性篩選（符號計算）</h2>
<p><b>想法</b>：可積性的一個標準判準是存在 3-local 守恆量 $Q_3=\sum[h_{i,i+1},h_{i+1,i+2}]+\sum X_{i,i+1}$，等價於 <b>Reshetikhin 條件</b> $[h_{12}+h_{23},[h_{12},h_{23}]]=X_{12}-X_{23}$。$X\mapsto X_{12}-X_{23}$ 是常數線性映射 $M$，所以可解 ⇔ $N^\dagger b(\text{參數})=0$（$N$ 是 $M$ 的左零空間）。這樣就得到耦合常數上的<b>精確多項式條件</b>，再用 Gröbner basis 求出可積的參數軌跡（<code>spinchain/reshetikhin.py</code>）。</p>
<table><tr><th>模型族</th><th>Gröbner basis（=0 才可積）</th><th>sympy 求出的軌跡</th></tr>@@resh_rows@@</table>
<div class="box warn"><b>發現的盲點</b>：XXZ＋縱向場、XXX＋任意方向場、XXZ＋DM＋縱向場其實都可積（外場與 H 對易，或可用 twist 消掉），但 Reshetikhin 的固定形式 ansatz（把外場也放進 $h$）把它們判成不可積。也就是說，這個條件在這種寫法下不是規範不變的。</div>
<p><b>補強測試</b>（<code>spinchain/local_charges.py</code>）：在 L=6、7 的週期鏈上，對最一般的 3-site 平移不變 ansatz（64 個未知數）求 $[H,Q_3]=0$ 的零空間，再看它在「真正 3-local」Pauli 字串上的秩。秩 >0 表示存在真正的 3-local 守恆量。這是浮點 SVD，屬於<span class="tag h">數值證據</span>。</p>
<table><tr><th>模型（括號內為已知答案）</th><th>L=6 秩</th><th>L=7 秩</th><th>判定</th></tr>@@lc_rows@@</table>
<p>12 個測試點的判定全部與已知物理一致（free-fermion 點如 XY＋場、橫場 Ising 秩為 2，對應額外的守恆量）。探索族 $J_xXX+J_zZZ+a(XZ+ZX)+h_xX$ 的 Gröbner 結果是：$h_x\neq0$ 時可積需要 $a=0$ 且 $J_xJ_z=0$；在 rank-1 點 $a^2=J_xJ_z$ 上一般化測試也給 0。這和「傾斜場中的 Ising」不可積一致。<br><b>評估</b> <span class="tag r">重現已知結果</span>：這次沒有新物理，但做出了一條可以擴大規模的管線（符號篩選 → 一般化數值確認），下一步可以套到 spin-1 或非 difference-form 的模型族（參見 de Leeuw–Pribytok–Ryan 的分類工作）。</p>
<p><small>註：macOS Accelerate 版 numpy 的 matmul 在計算時印出 overflow／divide 警告，但所有結果都與預期相符，L=6 與 L=7 也一致，所以判定這些警告是假警報。</small></p>

<h2>5. 實作三：SAT 構造搜尋管線（Schur 數）</h2>
<table><tr><th>實例</th><th>結果</th><th>秒</th><th>驗證</th></tr>@@schur_rows@@</table>
<p>S(4)=44 的一組構造（已獨立驗證每一類都是 sum-free）：<br><code>@@schur_cert@@</code></p>
<p><b>評估</b> <span class="tag r">重現已知結果</span>：S(4)=44 是 Baumert 1965 年的結果。這裡只是示範「SAT 求解 → 證書 → 獨立檢查」的流程：n=45 判為 UNSAT 只靠 solver 本身，沒有產生並檢查 DRAT 證明；要挑戰新的下界，例如 WS(5) 或多色 Ramsey，需要對稱性破缺加上大量算力。</p>

<h2>6. 誠實總結與下一步建議</h2>
<ul>
<li><span class="tag v">已驗證計算</span> #993：單峰性窮舉驗證到 N≤@@maxN@@（三重交叉檢查）。<b>不是證明。</b></li>
<li><span class="tag r">重現</span> 自旋鏈可積性篩選、Schur 數 SAT。</li>
<li><span class="tag h">待做</span> 最值得接著做的方向：
 <ol><li>把 #993 往 33–34 頂點推（下一步需要約 2 小時到 1 天的 CPU），同時把方法寫成短文或論壇貼文，並附上程式碼供他人重現；</li>
 <li>安裝 Lean 4＋Mathlib（約 5 GB），對 OEIS Open 剩下的題目跑 LLM prover，只接受能通過 Lean 編譯的證明；</li>
 <li>把 46 題「有限計算可判定」的 Erdős 題逐題看過，挑出另一個可以窮舉的題目（例如 #23、#149、#167 的小圖情況，用 SAT 或 nauty 處理）；</li>
 <li>把自旋鏈管線擴充到 spin-1 的模型族。</li></ol></li>
</ul>
<p><small>erdosproblems.com 封鎖了自動抓取（HTTP 403），題目狀態改從 teorth/erdosproblems 的 GitHub 資料（problems.yaml）讀取。所有程式碼與結果 JSON 都在 ai-math-survey/ 下，可以重跑；報告由 <code>make_report.py</code> 產生。</small></p>
</body></html>"""
for k_, v_ in {"short_rows":short_rows,"maxN":str(maxN),"rows":"".join(rows),"brute":"".join(brute) or "<tr><td colspan=7>（執行中或未完成）</td></tr>","nlc26":nlc26,"resh_rows":resh_rows,"lc_rows":lc_rows,"schur_rows":schur_rows,"schur_cert":html.escape(str(schur_cert))}.items():
    H = H.replace("@@"+k_+"@@", v_)
open(os.path.join(B, 'report.html'), 'w').write(H)
print('written, maxN =', maxN)
