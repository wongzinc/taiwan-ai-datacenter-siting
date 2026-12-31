# Data sources and redistribution

- Taiwan Power Company, 114 年電業年報 (2025), V101 tables 2–3; PDF pages 103 and 105. [Archived PDF used in the original study](../data/sources/114年電業年報.pdf) (156 pages). [Official Taiwan Power Company annual-report entry](https://www.taipower.com.tw/2289/2345/50429/54971/57690/normalPost); the direct official PDF URL has not been independently verified. SHA-256 of the original research copy: `5ec6d4d19ab8206132efc80853336a71c399be38c29cbe9b44bd3b5d30258e49`. Regional peak supply/demand units are provisionally interpreted as MW; transformer utilization is the published percentage, not recomputed from MVA/MW.
- 經濟部產業園區管理局轄管產業園區範圍圖, 2026-04-30, https://data.gov.tw/dataset/25598 ; three polygon centroids. Hsinchu and Kaohsiung representative coordinates are from https://zh.wikipedia.org/wiki/新竹科學園區 and https://en.wikipedia.org/wiki/Kaohsiung_Science_Park (2026-12-02, unofficial).
- 水利署《114 年水利統計》（2025），[完整研究保存版 PDF](../data/sources/中華民國114年水利統計%28光碟版%29.pdf) (252 pages), table 54, printed pp. 204–207 / PDF pp. 215–218: capacity_2025 (m³/day); table 55, PDF p. 219: management-office annual totals. [Official WRA publications](https://www.wra.gov.tw/News.aspx?n=2953). SHA-256: `e340fba1799a1855c0f129f41e36635fb65c41c384c0b98a8607d9ad7128db45`.
- 台灣自來水股份有限公司，[台灣自來水公司供水系統原始 CSV](../data/sources/台灣自來水公司供水系統.csv) and [original study input supp1.csv](../data/sources/supp1.csv) (141 records in each; decoded data rows identical). [Official open-data dataset](https://data.gov.tw/dataset/16891), under Government Open Data License v1.0 with attribution. annual_supply (m³/year) comes from the CSV, not its capacity column. CSV hashes: downloaded original `68b426b017b70cdc4dfb59b2cabeb4345d9e0d614570d2c2c574df5067aa32f3`; supp1.csv `d38d4417f03923f97ea68184ebc96f69bd3265e8732c02576fe44d0a25d48fca`.
- Management-office year cross-check: [水利署自來水供水量及水費收入](https://www.wra.gov.tw/News_Content.aspx?n=2945&s=7412), table 20420-01-01; the same totals are independently verifiable in the archived PDF table 55 and [original table 55 Excel](../data/sources/2025%20年水利統計年報.xls). The latter is one worksheet, not the complete yearbook. SHA-256 of XLS: `409c0968a0e3bcd545cba9e3b3e52a72cade4feed2a838bdbd90ac616f8aec48`. All five water capacity values, five annual supply values and five management-office totals were checked against the published processed inputs on 2026-12-31. Nantou capacity is 149,100 m³/day in the yearbook; the raw Taiwan Water CSV capacity (113,100) was not used in the scoring model.
- Network analysis: CAIDA PeeringDB snapshot 2025-12-31 https://data.caida.org/datasets/peeringdb-v2/2025/12/ ; TWIX https://www.cht.com.tw/home/business/TWIX/arch.html ; FOX https://www.fox.net.tw/ ; government address data https://data.gov.tw/dataset/172808 and https://data.gov.tw/dataset/172400 . Original audit: 23 candidates, 14 included (12 PeeringDB, 2 TWIX). Public edition contains only five-site aggregate calculated metrics, not a facility extract.

Taiwan Government Open Data License v1.0: https://data.gov.tw/license (applies when a dataset is supplied under that license; preserve attribution). PeeringDB acceptable use policy: https://www.peeringdb.com/aup — redistribution restrictions apply; obtain permission before publishing the original extract. The software license for a PeeringDB client is not a license for its data. Report figures and third-party GIS source files are held back pending review. No license is asserted for third-party material beyond its original terms.

## GIS data publication review

| Material | Publication approach |
| --- | --- |
| Park representative-point inputs, computed aggregate network indicators and MCDA results | Continue publicly providing research-derived numerical inputs and outputs, with source attribution. |
| Government industrial park boundary and address datasets | The three linked data.gov.tw datasets identify the Government Open Data License v1.0. Reuse/redistribution of those licensed government records is permitted subject to required attribution and other license conditions. The original GIS audit mixed these sources with third-party facility information; no mixed facility inventory or raw address file is published. |
| PeeringDB facility extracts, original audit list, and coordinates | Keep local pending confirmation of redistribution permission; the PeeringDB AUP restricts reproduction and onward transfer. |
| 70 individually identified facility distances and nearest-facility details | Keep local as a conservative approach: the distances can reveal underlying facility locations. No blanket right to redistribute these results is assumed. |
| GIS and MCDA calculation code, empty input template, synthetic tests | Public. |

Government source attribution:
- 經濟部產業園區管理局，2026，園管局各產業園區範圍圖（2026-04-30 版）：https://data.gov.tw/dataset/25598
- 臺中市政府民政局，2025，臺中市114年GIS門牌號碼各月份版本（12 月版）：https://data.gov.tw/dataset/172808
- 高雄市政府民政局，2025，高雄市114年門牌坐標資料-TWD97：https://data.gov.tw/dataset/172400
- These government datasets are released under the Government Open Data License v1.0: https://data.gov.tw/license . The license applies to those government data, not to other providers' material.

CAIDA-required citation: The CAIDA UCSD PeeringDB Dataset, 2025-12-31, https://www.caida.org/catalog/datasets/peeringdb/ . Follow the [CAIDA Public AUA](https://www.caida.org/about/legal/aua/public_aua/) and dataset page instructions for reporting publications using the dataset. PeeringDB AUP: https://www.peeringdb.com/aup . No redistribution permission for the combined facility inventory was verified. Access to information is not in itself permission to redistribute it.

See the [step-by-step guide](GIS_REPRODUCTION.md) for reproducing the original study locally.
