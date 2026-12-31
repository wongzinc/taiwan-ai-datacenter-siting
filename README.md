# AI 資料中心該設在哪裡？

**基於 GIS、多準則決策與敏感度分析之臺灣園區選址研究**

AI Data Center Siting in Taiwan — A GIS-based multi-criteria assessment of electricity, water resources and network infrastructure.

[![Reproduce MCDA](https://github.com/wongzinc/taiwan-ai-datacenter-siting/actions/workflows/reproduce.yml/badge.svg)](https://github.com/wongzinc/taiwan-ai-datacenter-siting/actions/workflows/reproduce.yml)

本研究比較南崗、全興、屏南、南科高雄及新竹五個候選園區，從電力、水資源及網路三個構面建立五項評估指標，再以 GIS、多準則決策分析（MCDA）及敏感度分析比較選址條件。本專案保留 V101 研究所使用的數值與計算流程。

**快速查看：** [互動 GIS 地圖](https://wongzinc.github.io/taiwan-ai-datacenter-siting/) · [輸入資料 CSV](#input-csv) · [評分與結果 CSV](#result-csv) · [重現方法](#reproduce) · [驗證紀錄](docs/VALIDATION.md)

<a name="input-csv"></a>

## 1. 研究輸入資料（CSV）

以下六份 CSV 存放於 [data/processed/](data/processed/)，為原研究整理完成、可直接用於計算的資料，而非原始年報或完整第三方資料庫。點擊檔名可直接查看或下載；右欄提供原始來源與查閱位置。

| 資料與報告位置 | GitHub CSV（筆數） | 欄位及原始來源 |
| --- | --- | --- |
| 區域尖峰供電與用電需求（表 2） | [regional_power.csv](data/processed/regional_power.csv)（3） | 北、中、南區尖峰供電能力、尖峰用電需求量。來源：台灣電力公司《114 年電業年報》，[114年電業年報.pdf](data/sources/114年電業年報.pdf) 第 **103 頁**「尖峰電力供需」。[台電官方年報入口](https://www.taipower.com.tw/2289/2345/50429/54971/57690/normalPost) |
| 相關變電所主變壓器負載（表 3） | [substations.csv](data/processed/substations.csv)（5） | 變電所、裝置容量（MVA）、尖峰負載（MW）、公布利用率（%）。來源：[114年電業年報.pdf](data/sources/114年電業年報.pdf) 第 **105 頁**「變電所負載實績－超高壓變電所」。園區與設備配對參考 [台電供電充裕園區公告](https://hc2.taipower.com.tw/media/yxyhwmxe/特定產業園區.pdf?mediaDL=true) 及 [台電變電所開放資料](https://data.gov.tw/dataset/16874)。 |
| 五個候選園區代表點（表 4） | [park_points.csv](data/processed/park_points.csv)（5） | 園區、電力分區、WGS84 經緯度、圖資來源、日期及取得方法。來源：[園管局各產業園區範圍圖](https://data.gov.tw/dataset/25598)（2026-04-30 版）、[新竹科學園區](https://zh.wikipedia.org/wiki/新竹科學園區)與[高雄科學園區](https://en.wikipedia.org/wiki/Kaohsiung_Science_Park)非官方座標（2026-12-02 查閱）。 |
| 供水能力與年度配水量（表 5） | [water_inputs.csv](data/processed/water_inputs.csv)（5） | 供水系統名稱、代號、每日供水能力（m³/日）、年度配水量（m³/年）。供水能力採水利署[《中華民國114年水利統計》PDF](data/sources/中華民國114年水利統計%28光碟版%29.pdf)表 54，印刷頁 **204–207**（PDF 頁 215–218）；年度配水量及供水範圍採[台灣自來水公司供水系統.csv](data/sources/台灣自來水公司供水系統.csv)（研究使用同內容的 [supp1.csv](data/sources/supp1.csv)）。[台水官方資料集](https://data.gov.tw/dataset/16891)。 |
| 配水量年度核對 | [water_year_check.csv](data/processed/water_year_check.csv)（5） | 各管理處官方 2025 年度配水量、台水 CSV 加總值（m³/年）。來源：[水利署「114 年自來水供水量及水費收入」](https://www.wra.gov.tw/News_Content.aspx?n=2945&s=7412)，表 20420-01-01，年度表 PDF 第 13 頁。亦可直接核對[《中華民國114年水利統計》PDF](data/sources/中華民國114年水利統計%28光碟版%29.pdf)第 219 頁表 55 或 [2025 年水利統計年報.xls](data/sources/2025%20年水利統計年報.xls)；用於核對年度，不直接作為評分指標。 |
| 網路互連設施地理可及性（表 6） | [network_metrics.csv](data/processed/network_metrics.csv)（5） | 五個園區的最近設施距離（km）與 10、20、30、50 km 內設施數量。資料源為 [CAIDA PeeringDB 歷史快照（2025-12-31）](https://data.caida.org/datasets/peeringdb-v2/2025/12/) 與補充交換節點；距離及數量由本文 GIS 計算。詳見下節。 |

**原始電力資料定位：** 台灣電力公司《114 年電業年報》（2025 年資料）原研究保存版已上傳至 [114年電業年報.pdf](data/sources/114年電業年報.pdf)（156 頁）。可直接查閱 PDF 第 103、105 頁，或前往[台電官方年報入口](https://www.taipower.com.tw/2289/2345/50429/54971/57690/normalPost)查找。官方 PDF 原始直連尚未獨立確認；本專案所附 PDF 與研究使用的保存檔完全相同，SHA-256：`5ec6d4d19ab8206132efc80853336a71c399be38c29cbe9b44bd3b5d30258e49`。區域尖峰供需原表未標示單位，模型暫以 MW 處理；主變壓器利用率採年報公布值。

**水資源原始資料下載：** 原研究保存的文件已置於 [data/sources/](data/sources/)。

| 原始檔案 | 研究用途與查閱位置 |
| --- | --- |
| [《中華民國114年水利統計》PDF](data/sources/中華民國114年水利統計%28光碟版%29.pdf)（252 頁） | 水利署《114 年水利統計》（2025 年），原研究保存的完整光碟版 PDF。表 54（PDF 第 215–218 頁／印刷頁 204–207）為五供水系統的供水能力；表 55（PDF 第 219 頁）可核對管理處配水量。[水利署官方統計書刊](https://www.wra.gov.tw/News.aspx?n=2953) · [館藏紀錄](https://www.wra.gov.tw/NewsBook_Content.aspx?Identifier=98812&n=35)。 |
| [台灣自來水公司供水系統.csv](data/sources/台灣自來水公司供水系統.csv)（141 筆） | 原始下載版台水供水系統資料，包含各系統代號、供水範圍、供水能力及上年度配水量。[政府資料開放平臺](https://data.gov.tw/dataset/16891)。 |
| [supp1.csv](data/sources/supp1.csv)（141 筆） | 原研究實際使用的台水 CSV 保存檔。與上述原下載版解碼後的所有資料列完全相同，保留原檔名及原始位元內容供重現。 |
| [2025 年水利統計年報.xls](data/sources/2025%20年水利統計年報.xls) | 原研究保存的水利統計表 55「供水戶口數暨人日配水量」單一工作表，提供各管理處的年度配水總量，作為交叉核對補充資料；並非完整年報或表 54。 |

**如何核對表 5：** 在台水 CSV 以供水系統代號 429（南投）、1101（彰化）、1350（牡丹）、701（高雄區）、301（新竹）篩選年度配水量；每日供水能力則使用水利統計表 54 公布值。本次已確認五筆年度配水量、五筆每日供水能力及五個管理處的年度配水量合計均與公開的 `water_inputs.csv`／`water_year_check.csv` 一致。特別注意南投系統：台水 CSV 的供水能力為 113,100 m³/日，但原研究統一採水利統計表 54 的 149,100 m³/日；不應混用來源。原始資料核對後即可使用 [water_scores.csv](results/water_scores.csv) 或重現程式計算利用率及評分。

### 網路 GIS 的來源與處理

| 資料來源 | 用途 |
| --- | --- |
| [CAIDA PeeringDB Dataset](https://www.caida.org/catalog/datasets/peeringdb/) · [2025 年 12 月歷史快照目錄](https://data.caida.org/datasets/peeringdb-v2/2025/12/) | 取 2025-12-31 快照中臺灣設施、地理位置、網路登錄資料及 IXP 資訊。 |
| [中華電信 TWIX 網路架構](https://www.cht.com.tw/home/business/TWIX/arch.html) · [交換中心網路品質量測系統建置實例](https://noc.twaren.net/noc_2008/Download/download_thesesfile.php?id=498002220) | 確認兩處補充交換節點。 |
| [臺中市 GIS 門牌（114 年 12 月）](https://data.gov.tw/dataset/172808) · [高雄市 TWD97 門牌座標（114 年）](https://data.gov.tw/dataset/172400) | 補充節點的地理位置；高雄資料轉為 WGS84。 |
| [國網中心 FOX](https://www.fox.net.tw/) | 網路交換中心及接入條件的背景資料。 |

設施需有有效座標，且符合至少兩個不同 ASN 登錄於同一設施，**或**為 IXP／其交換節點。同址去重後，原研究的 23 筆審核紀錄中共有 14 處納入（PeeringDB 12 處、補充節點 2 處）。五園區與 14 處設施逐一配對，計算 70 筆 WGS84 橢球面測地線距離；每個園區取最短距離，並統計不同半徑內的設施數量。

公開的 [network_metrics.csv](data/processed/network_metrics.csv) 已完整提供後續評分所需的五園區彙總指標。原始設施審核清冊及 70 筆逐筆距離未放在公開儲存庫；取得原始清冊後，可依 [GIS 逐步操作指南](docs/GIS_REPRODUCTION.md) 重新生成。

<a name="result-csv"></a>

## 2. 計算結果（CSV）

下列九份 CSV 位於 [results/](results/)。這些都是由研究輸入資料經計算得到的結果，可在 GitHub 直接檢視，也可透過 [run_all.py](scripts/run_all.py) 重新產生。筆數不包含標題列。

| 要找的數據 | GitHub CSV（筆數） | 內容 |
| --- | --- | --- |
| 電力評分（表 8） | [power_scores.csv](results/power_scores.csv)（5） | 區域供電餘裕、兩項指標正規化分數、電力評分與排名。 |
| 水資源評分（表 9） | [water_scores.csv](results/water_scores.csv)（5） | 日均配水量（m³/日）、供水系統利用率（%）、水資源評分與排名。 |
| 網路評分（表 10）及半徑比較 | [network_radius_sensitivity.csv](results/network_radius_sensitivity.csv)（20） | 10、20、30、50 km 下各園區的網路分數與排名；篩選 radius_km=20、alpha=0.5 即為基準網路評分。 |
| 五項正規化指標 | [normalized_matrix.csv](results/normalized_matrix.csv)（5） | 五項指標的 Min-Max 正規化分數（0–1；網路數量採 20 km）。 |
| 三構面與綜合評分（表 11） | [baseline_scores.csv](results/baseline_scores.csv)（5） | 電力、水資源、網路及綜合評分（0–100 分）與綜合排名。 |
| 電力構面權重分析 | [power_weight_sensitivity.csv](results/power_weight_sensitivity.csv)（505） | 供電餘裕權重 0–100%，以 1 個百分點變動，101 組 × 5 園區。為補充驗證結果。 |
| 所有敏感度分析分數 | [mcda_sensitivity.csv](results/mcda_sensitivity.csv)（23,100） | 4,620 組情境 × 5 園區；每組參數、各構面分數（0–1）及綜合分數（0–100）。 |
| 各情境第一名 | [rank_sensitivity.csv](results/rank_sensitivity.csv)（4,620） | 每組權重、半徑及第一名園區；並列時以分號分隔園區 ID。 |
| 第一名次數（表 12） | [winner_summary.csv](results/winner_summary.csv)（6） | 五園區單獨第一的次數，加上一列並列第一情境數。 |

### 驗證與 GIS 輸入格式

| GitHub CSV | 用途 |
| --- | --- |
| [reference_baseline.csv](docs/reference_baseline.csv) | 原研究保留的五筆基準評分，用於核對重現結果。 |
| [facility_input_template.csv](docs/facility_input_template.csv) | GIS 設施清冊的欄位模板，只有標題列，不含真實設施資料。 |

以上列出 17 份模型輸入、結果及驗證／格式 CSV；加上第 1 節兩份台水原始 CSV，共 19 份公開 CSV。欄位定義另見 [資料字典](docs/DATA_DICTIONARY.md)。

### 園區代碼及權重欄位

| 代碼 | 園區 |
| --- | --- |
| NK | 南崗產業園區 |
| CH | 全興產業園區 |
| PN | 屏南產業園區 |
| KH | 南科高雄園區 |
| HS | 新竹科學園區 |

敏感度分析中的 `w_E`、`w_W`、`w_N` 分別表示電力、水資源及網路構面的權重，三者總和為 1；`alpha` 為最近互連設施距離的權重，周邊設施數量權重為 1 − alpha；`radius_km` 為周邊設施統計半徑。 `TIE` 代表並列第一。

## 3. 研究方法與主要結果

| 構面 | 指標 | 評分方向 |
| --- | --- | --- |
| 電力 | 區域尖峰供電餘裕（供電能力 − 用電需求） | 越高越好 |
| 電力 | 主變壓器利用率 | 越低越好 |
| 水資源 | 供水系統利用率（年度配水量 ÷ 365 ÷ 每日供水能力 × 100%） | 越低越好 |
| 網路 | 最近互連設施距離 | 越短越好 |
| 網路 | 周邊互連設施數量 | 越多越好 |

五項指標採 Min-Max 正規化，再以簡單加權法（SAW）整合為各構面與綜合分數。若某指標在全部候選園區均相同，該指標不提供區分資訊，故不納入該組加權計算。

基準模型：電力內部兩項指標及網路內部兩項指標各占 50%；三構面各占 1/3；網路統計半徑 20 km。

### 基準評分

| 排名 | 園區 | 綜合評分 |
| ---: | --- | ---: |
| 1 | 全興 | 86.80 |
| 2 | 南崗 | 72.54 |
| 3 | 新竹 | 41.67 |
| 4 | 屏南 | 30.77 |
| 5 | 南科高雄 | 26.77 |

查看 [完整基準評分 CSV](results/baseline_scores.csv)。

### 敏感度分析

三構面權重以 5 個百分點為間隔，總和為 100%，共 231 組配置；分別搭配四種網路半徑（10、20、30、50 km）及五種最近設施距離權重（0%、25%、50%、75%、100%），合計 231 × 4 × 5 = 4,620 組情境。

| 園區 | 單獨第一的情境數 |
| --- | ---: |
| 南崗 | 2,289 |
| 全興 | 1,946 |
| 新竹 | 379 |
| 屏南 | 0 |
| 南科高雄 | 0 |
| 並列第一 | 6 |
| 合計 | 4,620 |

查看 [第一名次數 CSV](results/winner_summary.csv) · [4,620 組情境第一名](results/rank_sensitivity.csv) · [23,100 筆完整評分](results/mcda_sensitivity.csv)。

全興在基準情境排名第一，南崗則在更多測試情境排名第一，顯示選址結果受各構面的相對權重及網路評估設定影響。

<a name="reproduce"></a>

## 4. 如何重現研究

### 公開資料：重算全部評分和敏感度分析

安裝 Python 3.10 以上，下載 GitHub 專案（Code → Download ZIP）或使用 Git：

```bash
git clone https://github.com/wongzinc/taiwan-ai-datacenter-siting.git
cd taiwan-ai-datacenter-siting
python scripts/run_all.py
```

不需要額外安裝套件。此命令讀取第 1 節的公開指標、重新生成第 2 節的所有結果，並核對原始基準分數及 4,620 組第一名序列。

### 具原始設施清冊：從地理座標重新計算 GIS

```bash
python -m pip install -r requirements.txt
python scripts/reproduce_gis.py --facility-audit private_archive/facility_audit.csv
python scripts/run_all.py --network-metrics private_gis_results/network_metrics.csv --output-dir private_gis_results/scoring
```

第一個 GIS 程式使用五園區座標及原始設施清冊生成 70 筆距離，計算最近設施距離與周邊設施數量，再將新算出的 GIS 指標交給 MCDA。原始清冊需由研究作者或資料提供者取得，模板及來源取得方式見 [GIS 中文逐步重現指南](docs/GIS_REPRODUCTION.md)。

| 本地檔案（不在公開 GitHub） | 說明 |
| --- | --- |
| `private_archive/facility_audit.csv` | 原始 23 筆候選設施審核及座標（14 筆納入）。 |
| `private_gis_results/distances.csv` | 重新計算的 70 筆園區與設施距離。 |
| `private_gis_results/network_metrics.csv` | 重新計算的五園區彙總網路指標，供 MCDA 使用。 |
| `private_gis_results/network_metrics_details.csv` | 加上最近設施名稱與 ID 的詳細網路結果。 |
| `private_gis_results/scoring/` | 以新 GIS 數據重算的九份評分與敏感度分析 CSV。 |

原始資料取得、園區邊界幾何中心及設施人工審核仍需獨立進行；公開流程可完整重算已整理指標的評分，有原始設施清冊即可進一步重算距離與設施數量。

### 驗證

原研究保存包已在本地執行端到端重現驗證：70 筆距離、5 個最近設施、20 個半徑計數、4,620 組第一名，以及 23,100 筆情境評分均通過核對（浮點數誤差容許範圍內）。

[GitHub Actions 自動驗證](https://github.com/wongzinc/taiwan-ai-datacenter-siting/actions/workflows/reproduce.yml) 使用公開資料重現評分，並使用虛構座標測試 GIS 演算法；[已通過的執行紀錄](https://github.com/wongzinc/taiwan-ai-datacenter-siting/actions/runs/52932614442)可下載重現後的 CSV artifacts。詳見 [驗證紀錄](docs/VALIDATION.md)。

## 5. 資料來源、其他文件與研究限制

- [原始資料來源與授權](docs/DATA_SOURCES.md)
- [全部欄位定義](docs/DATA_DICTIONARY.md)
- [研究報告目錄](report/)
- [研究圖表說明](figures/README.md)
- [GIS 互動地圖](https://wongzinc.github.io/taiwan-ai-datacenter-siting/)
- [原始研究保存包說明](docs/ARCHIVE.md)

本研究用於候選園區的初步比較：供電餘裕及主變壓器利用率並非實際核供容量；年度供水利用率非枯水期或新增供水能力；網路地理距離及設施數量不等同延遲、頻寬或實際網路接入；兩科學園區代表點採非官方座標，土地條件未納入評分。

第三方原始資料依各來源條款處理。公開資料包含原始電力及水資源來源檔、原研究整理資料、彙總指標及計算結果；具設施層級資訊的原始清冊及逐筆距離保留於本地，並非公開下載檔。
