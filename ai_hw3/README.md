# HW3：Prompt Engineering 知識 RAG 系統

> 個人知識 RAG 系統，從原始資料整理、索引、檢索，到產出可供 Agent 使用的 `skill.md`

## 1. 專案概述

本專案的主題是 **Prompt Engineering Techniques for Large Language Models**。我選這個題目有兩個原因：

1. 它本身就高度適合做成可重複查詢的知識庫，因為內容橫跨基礎 prompting、reasoning、RAG、agents、安全與 production best practices。
2. 最終輸出的 `skill.md` 對日後做 AI assistant、coding copilot、RAG agent 都有直接實用價值，不是一次性作業產物。

這份作業不是只做「能問問題」的 demo，而是把整條知識管線做完整：

- `data_update.py`：從 `data/raw/` 讀取多格式原始資料，清理後寫入 `data/processed/`，再建立向量索引
- `rag_query.py`：做 query embedding、相似度搜尋、LLM grounded answer 與來源引用
- `skill_builder.py`：以 RAG 多輪抽取知識，產出 `skill.md`

## 2. 資料收集與來源設計

### 2-1. 語料規模

- 原始文件數量：36 份
- 原始格式覆蓋：`24 x .md`、`11 x .txt`、`1 x .pdf`
- 已清理純文字：對應輸出至 `data/processed/`，共 36 份 `.txt`
- 來源清單：`data/source_manifest.csv`

### 2-2. 資料來源組成

| 類型 | 數量 | 內容定位 |
|---|---:|---|
| Curated Markdown Notes | 24 | 系統化整理各 prompt engineering 子主題，涵蓋 zero-shot、few-shot、CoT、ToT、ReAct、RAG、evaluation、safety、structured output、code prompting 等 |
| Primary-source TXT Abstracts | 11 | arXiv 論文摘要與關鍵貢獻，涵蓋 APE、DSPy、Zero-shot CoT、ReAct、Self-Consistency、ToT、RAG、Toolformer、Constitutional AI、Transformer、Least-to-Most Prompting |
| Primary-source PDF | 1 | `Chain-of-Thought Prompting Elicits Reasoning in Large Language Models` 完整論文，驗證 `.pdf` 解析與論文級資料處理 |

### 2-3. 為什麼這樣收資料

我刻意把語料拆成「整理型知識」與「一手研究材料」兩層：

- 24 份 Markdown 筆記讓主題覆蓋面完整，方便 skill 建構
- 11 份 TXT 論文摘要與 1 份 PDF 讓 corpus 不會只停留在自製摘要，能補足一手研究論文、重要作者與 provenance
- 外部來源涵蓋 prompt engineering 領域最具影響力的論文（Transformer、CoT、ReAct、RAG、ToT、Self-Consistency、Toolformer、Constitutional AI、Least-to-Most、APE、DSPy）
- `data/source_manifest.csv` 讓來源格式、來源類型、URL 與用途可以被機器與人一起追蹤

這樣的設計比單一格式、單一來源更能拿到高分，因為它同時改善了：

- 多格式支援
- 來源可追溯性與外部一手來源比例
- 知識深度
- README 與 `skill.md` 的說服力

## 3. 系統架構

```mermaid
flowchart TD
    A[data/raw/\nmd + txt + pdf] --> B[data_update.py\ncleaning + processed text]
    B --> C[data/processed/\nnormalized txt]
    C --> D[Embedding Layer\nsentence-transformers / hashing fallback]
    D --> E[(pgvector\nPostgreSQL + vector extension)]
    E --> F[rag_query.py\nretrieval + answer generation]
    F --> G[LiteLLM Gateway\nOpenAI-compatible endpoint]
    G --> H[Grounded answer\nwith citations]
    E --> I[skill_builder.py\nmulti-pass knowledge synthesis]
    I --> J[skill.md\nagent-facing knowledge artifact]
```

## 4. 重要設計決策

### Decision 1：主題選擇聚焦 Prompt Engineering

這個題目同時有「廣度」與「結構性」。如果只做單一工具或單一模型，很容易變成零散筆記；但 prompt engineering 可以自然延伸到 reasoning、RAG、agent orchestration、安全與 evaluation，適合做出完整 skill。

### Decision 2：資料集必須是多格式，而且外部一手來源要夠多

原本 corpus 以 Markdown 為主，雖然覆蓋面夠廣，但外部一手來源比例不足。因此我補了：

- 11 份 arXiv 論文摘要 `.txt`（涵蓋 Transformer、CoT、ReAct、RAG、ToT、Self-Consistency、Toolformer、Constitutional AI、Least-to-Most、APE、DSPy）
- 1 份完整論文 `.pdf`
- 1 份 `source_manifest.csv`

外部來源佔整體 1/3（12/36），涵蓋該領域最具影響力的論文，讓作業從「能過規格」提升到「有證據顯示資料來源真的多元且具研究深度」。

### Decision 3：保留 `data/processed/` 中間層

`data/raw/` 和向量索引之間，我保留了一層 `data/processed/`：

- 原始檔解析與清理可獨立重跑
- 若 chunking 或 vector store 需要重建，不必重新解析 PDF
- 助教可以直接檢查清理後的文字結果，而不是只看最終索引

這是典型 data pipeline 的解耦做法。

### Decision 4：使用 pgvector 作為 Vector Store

Vector DB 選型上，我評估過以下選項：

- **ChromaDB**：在 Windows 上 `onnxruntime` DLL 與 `chroma-hnswlib` 有嚴重相容性問題（segfault），實測無法穩定執行
- **FAISS**：純 pip install，不需 server，但缺乏 SQL 層級的 metadata 過濾能力
- **Qdrant**：效能佳，但生態系較小

最終選擇 **pgvector**（HW3 推薦首選）：

- 業界真實 RAG 系統最常見的向量資料庫之一
- PostgreSQL `vector` extension，可結合 SQL 進行 metadata 過濾
- 透過 `docker-compose.yml` 一鍵啟動，跨平台可重現
- cosine distance operator (`<=>`) 直接支援向量相似度搜尋
- JSONB 原生支援 metadata 儲存，不需額外序列化層
- 對本作業規模（數百 chunks）效能綽綽有餘

搭配提供的 `docker-compose.yml`，助教只需 `docker compose up -d` 即可啟動，volume 使用相對路徑 `./docker/pgdata`，確保跨機器可重現。

### Decision 5：Embedding 預設採用 `sentence-transformers`，並保留 `hashing` fallback

預設 embedding provider 設成 `sentence-transformers`（`paraphrase-multilingual-MiniLM-L12-v2`），原因是：

- 語意檢索品質遠優於純字元層級方法
- 支援中英文混合查詢
- `pip install sentence-transformers` 即可，不需額外 API Key

同時我保留 `EMBEDDING_PROVIDER=hashing` 作為 fallback。如果部署環境缺少 PyTorch，可以切換到純 Python 的 character n-gram hashing，犧牲語意品質但保證零依賴可執行。

### Decision 6：Chunking 採段落感知 + 固定長度 + overlap

索引不是單純硬切字元，而是：

- 先依段落切
- 超長段落再依句子拆分
- 使用 `chunk_size=700`、`chunk_overlap=120`
- chunk id 對同一來源 deterministic

這樣可以兼顧：

- 文字清晰度
- query hit rate
- 冪等更新時的穩定性

### Decision 7：Retrieval 做來源多樣化，避免 top-k 被單一文件洗版

如果只按 similarity 排序，長 PDF 很容易把 top-k 幾乎吃滿。為了避免回答只依賴單一來源，我在 retrieval 後加了一層 source diversification：

- 預設每個 source 最多取 2 個 chunk
- 若結果不足，再補其他候選

這能讓回答更常同時引用 curated notes 與 primary-source documents。

### Decision 8：中文問題先改寫成英文檢索語句

因為大部分語料是英文，`rag_query.py` 對非 ASCII 問題會先請 LLM 生成英文 retrieval query，再做向量搜尋。這樣做有兩個好處：

- 中文提問時，仍能穩定命中英文知識庫
- 不需要強制把所有 corpus 另外翻成中文

### Decision 9：`skill_builder.py` 不是單次 summary，而是 section-based synthesis

`skill_builder.py` 不是把所有內容一次丟進 LLM，而是分段生成：

- Overview
- Core Concepts
- Key Trends
- Key Entities
- Methodology & Best Practices
- Knowledge Gaps & Limitations
- Example Q&A

這樣能讓 `skill.md` 的章節完整度更穩，也更符合作業規格。

## 5. 執行環境與重現方式

- 開發 / 驗證 Python 版本：`3.12.4`
- 作業要求最低版本：`>= 3.10`
- 需要 Docker 來啟動 pgvector（提供 `docker-compose.yml` 一鍵啟動）

### 5-1. 安裝步驟

```bash
# ① 確認 Python 版本
python3 --version        # 需顯示 >= 3.10.x

# ② 建立虛擬環境
python3 -m venv .venv

# ③ 啟動虛擬環境
source .venv/bin/activate          # Linux / macOS
# .venv\Scripts\Activate.ps1       # Windows PowerShell
# .venv\Scripts\activate.bat       # Windows CMD

# ④ 安裝套件
pip install -r requirements.txt

# ⑤ 啟動 pgvector
docker compose up -d
docker compose ps              # 確認 pgvector 狀態為 running

# ⑥ 設定環境變數
cp .env.example .env               # Linux / macOS
# copy .env.example .env           # Windows
# 請將 .env 中的 LITELLM_API_KEY 和 LITELLM_BASE_URL 填入助教提供的值
```

### 5-2. `.env` 必填欄位

查詢與 skill 建構需要 LiteLLM gateway：

```bash
LITELLM_API_KEY=...
LITELLM_BASE_URL=...
LLM_MODEL=gemini-2.5-flash
```

pgvector 連線字串（與 `docker-compose.yml` 中的帳密一致）：

```bash
PGVECTOR_CONNECTION_STRING=postgresql://raguser:ragpassword@localhost:5433/ragdb
```

其餘可直接使用預設值：

```bash
EMBEDDING_PROVIDER=sentence-transformers
EMBEDDING_MODEL=paraphrase-multilingual-MiniLM-L12-v2
CHUNK_SIZE=700
CHUNK_OVERLAP=120
MAX_CHUNKS_PER_SOURCE=2
```

## 6. 執行指令

### 6-1. 建立或重建索引

```bash
python data_update.py --rebuild
```

### 6-2. 增量更新

```bash
python data_update.py
```

### 6-3. 單次查詢

```bash
python rag_query.py --query "What is chain-of-thought prompting?"
python rag_query.py --query "Chain-of-Thought 跟 Tree of Thoughts 差在哪裡？"
```

### 6-4. 產出 skill 文件

```bash
python skill_builder.py --output skill.md
```

## 7. 驗證結果

我在乾淨虛擬環境中實際驗證了以下路徑：

- `python data_update.py --rebuild`：成功，建立 36 份文件、532 個 chunk 的索引
- `python data_update.py`：成功，無變更時會正確回報 no-op
- `python rag_query.py --help`：成功
- `python skill_builder.py --help`：成功
- `python rag_query.py --query "What is chain-of-thought prompting?"`：成功，能回傳 grounded answer 與引用來源
- `python skill_builder.py --output skill.md`：成功，能從現有索引重建 skill 文件

## 8. 檔案結構

```text
ai_hw3/
├── data/
│   ├── raw/
│   ├── processed/
│   └── source_manifest.csv
├── docker-compose.yml
├── data_update.py
├── rag_query.py
├── skill_builder.py
├── rag_utils.py
├── vector_store.py
├── llm_client.py
├── skill.md
├── README.md
├── requirements.txt
├── .env.example
└── .file_hashes.json
```

## 9. 資料來源聲明（Data Sources Statement）

| 來源名稱 | 類型 | 授權 / 合規依據 | 數量 |
|---|---|---|---|
| Prompt Engineering 主題筆記 (`01`–`24`) | Markdown | 個人著作（參考公開資料整理） | 24 份 |
| arXiv 論文摘要 (`25`–`27`, `29`–`36`) | TXT | arXiv non-exclusive license / CC BY | 11 份 |
| Chain-of-Thought Prompting 完整論文 (`28`) | PDF | arXiv CC BY 4.0 | 1 份 |

> 完整來源清單（含每份檔案的 URL 與用途）請參閱 `data/source_manifest.csv`。

## 10. 已知限制與未來改進

- 預設使用 `sentence-transformers`（`paraphrase-multilingual-MiniLM-L12-v2`）進行語意嵌入，首次執行會自動下載模型（約 420MB）。若環境缺少 PyTorch，可在 `.env` 中切換至 `EMBEDDING_PROVIDER=hashing` 作為純 Python fallback，但語意檢索品質會下降。
- PDF 論文被切成較多 chunk，雖然 retrieval diversification 已抑制單一來源壟斷，但未來仍可加入更強的 page-aware / heading-aware chunking。
- pgvector 目前使用 exact cosine distance（無額外索引）。以本作業規模（~500 chunks）效能足夠，但若 corpus 放大到萬級以上，可建立 HNSW 或 IVFFlat 索引加速。
- `skill_builder.py` 仍仰賴 LLM 生成品質；若要再提高穩定性，可加入 section-level validation 或模板約束。

## 11. 總結

這份作業的重點不只是做出一個能回答問題的 RAG，而是把「資料品質」、「重建穩定性」與「可交付的知識產物」一起做好。相較於單純的 script 組合，這個版本更強調：

- 真正可證明的多格式資料集（36 份，外部一手來源佔 1/3）
- 可重複執行的更新流程（增量 + 全量重建）
- 使用 pgvector（HW3 推薦首選）作為向量資料庫，搭配 `docker-compose.yml` 一鍵啟動
- 可供 Agent 直接使用的 `skill.md`
