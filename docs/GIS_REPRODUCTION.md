# GIS 重現操作指南 / GIS reproduction

本指南對應 V101 研究的網路構面（表 6）、綜合評分及敏感度分析。分為兩種重現方式：

- **公開重現**：所有人可從已公開的五園區指標重算評分及 4,620 組情境，不需取得設施原始資料。
- **完整的距離計算重現（本地）**：取得原始、獲授權使用的設施審核清冊後，從座標重新計算 70 筆距離、各園區的最近設施及半徑內設施數量，再將新算出的數據直接交給評分程式。設施清冊及逐筆距離不放在公開 GitHub。

## 1. 下載與環境設定

安裝 Python 3.10 以上（建議 3.13）。從 GitHub 下載 ZIP 或使用 Git：

```bash
git clone https://github.com/wongzinc/taiwan-ai-datacenter-siting.git
cd taiwan-ai-datacenter-siting
python -m pip install -r requirements.txt
```

以下命令在專案根目錄執行。Windows 若使用 Python Launcher，將 `python` 換成 `py` 即可。

## 2. 無需私人資料：直接重現公開結果

```bash
python scripts/run_all.py
python -m unittest discover -s tests -v
```

查看 `results/baseline_scores.csv`、`results/winner_summary.csv`、`results/rank_sensitivity.csv`、`results/mcda_sensitivity.csv`。第一個命令核對基準分數以及 4,620 組情境的第一名序列；第二個命令使用虛構座標測試 GIS 計算，不讀取任何研究設施座標。

## 3. 準備本地原始清冊

作者的原始私人保存包包含 `data/processed/facility_audit.csv`、`results/distances.csv`、`results/network_metrics.csv`、`results/mcda_sensitivity.csv`。請在有合法存取權的情況下解壓縮，將這四份檔案分別複製到專案的 `private_archive/` 目錄，保留原檔名。不要將原始保存包或此目錄上傳 GitHub。

| 本地輸入 | 用途 |
| --- | --- |
| `data/processed/park_points.csv`（已公開） | 五個園區的 WGS84 代表點 |
| `private_archive/facility_audit.csv` | 23 筆候選設施審核紀錄，14 筆 include=True（12 筆 PeeringDB、2 筆補充交換節點） |
| `private_archive/distances.csv` | 原始 70 筆距離，用來逐筆核對（選用） |
| `private_archive/network_metrics.csv` | 原始最近設施及半徑計數，用來核對名稱、ID（選用） |
| `private_archive/mcda_sensitivity.csv` | 原始 23,100 筆情境分數，用來逐筆核對（選用） |

清冊最低欄位格式見 [facility_input_template.csv](facility_input_template.csv)：`id,name,latitude,longitude,include`。經緯度為 WGS84 十進位度；include 為 True/False。被排除設施可無有效座標。模板不包含任何真實設施。

### 3.1 若沒有原始清冊

請依 [資料來源](DATA_SOURCES.md) 與各來源的授權要求自行取得資料，或向研究作者詢問原始清冊的合法存取方式。原研究的資料整理方法為：

1. 使用 CAIDA 保存的 2025-12-31 PeeringDB 歷史資料，取得臺灣設施、地理座標、登錄網路（以不同 ASN 計數）與網際網路交換中心資訊。
2. 審核具有有效地理座標、至少兩個不同 ASN 登錄於同一設施，**或**具有 IXP／其交換節點功能的設施。
3. 依 TWIX 公開官方資訊與相關文獻補充臺中文心及高雄中山交換節點；門牌位置分別採臺中市政府 114 年 12 月 GIS 門牌資料及高雄市政府 114 年門牌座標資料。臺中資料提供 WGS84，高雄 TWD97 門牌座標需轉換為 WGS84。
4. 同地址設施去重，記錄人工納入／排除判斷，產生原研究的 23 筆候選、14 筆納入清冊。不能僅把最新的 PeeringDB 資料當作歷史快照。

三個工業園區的代表點來自 2026-04-30 官方園區邊界的幾何中心；另兩個科學園區採當時公開地理座標。本程式使用已公開的原研究五個代表點，不重新擷取邊界或計算中心點。

上述原始資料取得、門牌比對、園區中心點及人工審核仍需獨立執行；此指南不是自動擷取或重建原始清冊的程式。若以不同快照或自行審核清冊代替原始資料，不保證得到 V101 的數值。

## 4. 重新計算 GIS 距離

只需原始清冊即可產生所有距離並核對公開彙總指標：

```bash
python scripts/reproduce_gis.py --facility-audit private_archive/facility_audit.csv
```

若也保有全部原始結果，可額外逐筆比對 70 筆距離、最近設施識別及四個半徑的計數：

```bash
python scripts/reproduce_gis.py --facility-audit private_archive/facility_audit.csv --reference-distances private_archive/distances.csv --reference-metrics private_archive/network_metrics.csv
```

程式執行方式：

- 對五個園區與 14 處納入設施逐一配對，共 5 × 14 = 70 筆。
- 以 pyproj.Geod(ellps="WGS84") 計算 WGS84 橢球面最短測地線距離，公尺轉為公里。
- 每個園區取最小距離，並計數距離 ≤ 10、20、30、50 km 的設施。先計算後顯示，距離不預先四捨五入。
- 依園區 ID、設施 ID 對照參考資料；最近距離及逐筆距離容許誤差小於 10⁻⁸ km，數量必須完全一致。

預設輸出至 `private_gis_results/`，三份 CSV 如下：

| 檔案 | 內容 |
| --- | --- |
| `distances.csv` | 70 筆園區－設施配對距離 |
| `network_metrics.csv` | 五個園區的最近距離及四個半徑的設施數量（供下一步使用） |
| `network_metrics_details.csv` | 上述指標，加上最近設施的名稱與 ID |

`distances.csv` 和 `network_metrics_details.csv` 含設施層級資訊，留在本地。不應因其是計算結果而推定可自由散布。

## 5. 將新算出的 GIS 指標交給 MCDA

```bash
python scripts/run_all.py --network-metrics private_gis_results/network_metrics.csv --output-dir private_gis_results/scoring
```

如果保有原始情境分數，可逐筆核對：

```bash
python scripts/run_all.py --network-metrics private_gis_results/network_metrics.csv --output-dir private_gis_results/scoring --reference-scores private_archive/mcda_sensitivity.csv
```

這次評分直接讀取步驟 4 的新算指標，而非讀取 GitHub 預存的網路指標。電力、水資源沿用已公開的原研究輸入資料。程式輸出至 `private_gis_results/scoring/`，並核對基準分數與所有情境第一名；若指定參考分數還會逐筆核對 23,100 筆情境分數。

## 6. 核對原研究

本次更新已用原始私人保存包執行上述流程。70 筆距離與原始資料最大差異 6.96 × 10⁻¹³ km，五個最近設施及四個半徑的計數一致；23,100 筆情境分數最大差異 1.25 × 10⁻¹²，4,620 組第一名序列完全一致。

詳見 [驗證紀錄](VALIDATION.md)。GitHub 自動測試只使用公開指標及虛構 GIS 測試資料；不存取原始設施清冊。

## 7. 授權與避免誤傳

原始清冊、逐筆距離、含最近設施名稱的結果、第三方資料保存包均不得因執行本程式而被自動公開。`private_archive/`、`private_gis_results/` 已列入 .gitignore；請勿強制加入版本控制，也不要將私人輸出放在公開 results/ 或 GitHub Pages。各來源授權詳見 [DATA_SOURCES.md](DATA_SOURCES.md)。
