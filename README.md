# Agentic AI App Review Trend Analysis

An **agentic, multi-stage AI system** that analyzes Google Play Store reviews to surface **emerging user issues and feature requests** using semantic reasoning instead of traditional topic modeling.

Built as a modular, production-style pipeline with explicit agents, persistent memory, and fallback logic.

---

## What This Project Does

Given a Google Play Store app and a target date, the system:

* Collects app reviews over a rolling 30-day window
* Extracts granular issues and feature requests
* Consolidates semantically similar feedback into canonical topics
* Tracks daily topic frequency trends
* Generates structured reports for analysis

The system avoids LDA, BERTopic, or clustering-based topic models and instead uses **LLM-guided extraction + semantic similarity** for higher recall and clearer insights.

---

## Why This Is Different

Here’s the core idea:

Instead of forcing reviews into statistical topics, this system treats **each review as a signal**, then **reasons over meaning** to decide whether two statements describe the same underlying issue.

Example:

* “Delivery guy was rude”
* “Delivery partner behaved badly”
* “Delivery person was impolite”

All become:

> **Delivery partner rude**

This is handled through:

* High-recall extraction
* Semantic similarity
* Persistent topic memory across runs

---

## System Architecture

The pipeline is implemented as a **true agentic workflow**, where each agent has a single responsibility.

### Agents Overview

#### 1. Review Ingestion Agent

`agents/ingestion_agent.py`

* Ingests Google Play Store reviews (mocked for demo)
* Filters by date range
* Stores raw review data

---

#### 2. Preprocessing Agent

`agents/preprocessing_agent.py`

* Cleans review text
* Removes noise (URLs, emojis, duplicates)
* Performs basic language detection
* Splits reviews into analyzable units

---

#### 3. Topic Discovery Agent

`agents/topic_discovery_agent.py`

* Extracts granular issues and feature requests
* Designed for **high recall**
* Uses LLM-based reasoning when available
* Falls back to keyword-based extraction if no API key is present

Each extracted item is classified as:

* `issue`
* `feature_request`

---

#### 4. Topic Canonicalization Agent

`agents/topic_canonicalization_agent.py`

* Maps extracted statements to canonical topics
* Uses embeddings + cosine similarity
* Merges topics above a similarity threshold (default: 0.75)
* Creates new canonical topics when no match exists
* Generates concise, human-readable topic names

This agent is the core intelligence layer of the system.

---

#### 5. Topic Memory (Ontology Store)

`ontology/topic_memory.py`

* Persistent JSON-based topic memory
* Stores:

  * Canonical topic names
  * Alternate phrasings
  * Merge history
  * Embeddings
* Enables consistency across multiple runs

---

#### 6. Trend Aggregation Agent

`agents/trend_aggregation_agent.py`

* Tracks daily topic frequency
* Maintains a rolling 30-day window
* Produces trend-ready data

---

#### 7. Report Generator Agent

`agents/report_generator_agent.py`

* Generates reports in:

  * CSV
  * Markdown
  * JSON
* Designed for product, analytics, or research use

---

## Project Structure

```
Agentic-AI-Review-Trend-Analysis/
│
├── agents/
│   ├── ingestion_agent.py
│   ├── preprocessing_agent.py
│   ├── topic_discovery_agent.py
│   ├── topic_canonicalization_agent.py
│   ├── trend_aggregation_agent.py
│   ├── report_generator_agent.py
│   └── __init__.py
│
├── ontology/
│   ├── topic_memory.py
│   └── __init__.py
│
├── data/
│   ├── raw/
│   └── processed/
│
├── output/
│
├── main.py
├── requirements.txt
└── README.md
```

---

## Installation

```bash
git clone <your-repo-url>
cd Agentic-AI-Review-Trend-Analysis
```

Create a virtual environment:

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## LLM Support (Optional)

The system is **LLM-optional by design**.

### Supported Modes

* **With LLM API (Gemini / OpenAI)**

  * Used for topic extraction and canonical naming
  * Improves semantic quality

* **Without API key**

  * Falls back to deterministic logic
  * System still runs end-to-end

### Environment Variable Example

```bash
export GEMINI_API_KEY="your_api_key_here"
```

(Windows PowerShell)

```powershell
$env:GEMINI_API_KEY="your_api_key_here"
```

---

## Usage

Basic run:

```bash
python main.py --app-url com.swiggy.android --target-date 2024-06-30
```

### Arguments

* `--app-url` : Google Play app ID
* `--start-date` : Start date (default: 2024-06-01)
* `--target-date` : End date for analysis
* `--ontology-path` : Topic memory file
* `--output-dir` : Output directory

---

## Output

### CSV

Daily topic frequencies across the 30-day window.

### Markdown

Human-readable summary with trends.

### JSON

Structured, machine-readable report.

Example:

```
Delivery partner rude
Food quality issues
Maps not working
Late delivery at night
Bring back 10-minute delivery
```

---

## Design Goals

* High recall over perfect precision
* Minimal topic fragmentation
* Persistent learning across runs
* Clear, actionable outputs
* Clean agent boundaries

---

## Limitations

* Uses mock review data for demo purposes
* Best results require LLM access
* English-focused (extensible to other languages)
* No visualization layer yet

---

## Future Improvements

* Real Google Play scraping integration
* Multi-language support
* Sentiment-aware trends
* Dashboard visualization
* Alerting for spike detection

---

## Author

Built and structured by **T Harshavardhan**
Final-year BTech (CSE – AI & ML)

---
