# App Store Review Trend Analysis - Agentic AI System

A production-ready Agentic AI pipeline for analyzing Google Play Store review trends using multi-agent architecture with semantic topic consolidation.

## Overview

This system processes daily Google Play Store reviews (batch-wise) starting from June 1st, 2024 till a target date T, and produces a 30-day rolling trend analysis report. It uses an agentic AI architecture with specialized agents for each processing stage, avoiding traditional topic modeling approaches (LDA, BERTopic, etc.) in favor of LLM-based reasoning and semantic similarity.

## Key Features

- **Agentic AI Architecture**: Multi-agent system with specialized responsibilities
- **Semantic Topic Consolidation**: Uses embeddings and cosine similarity to merge similar topics
- **High Recall Topic Extraction**: LLM-based extraction prioritizes recall over precision
- **Persistent Topic Memory**: Ontology-based storage maintains canonical topics across runs
- **30-Day Rolling Trend Analysis**: Daily frequency tracking for identified topics
- **Multiple Output Formats**: CSV, Markdown, and JSON reports

## System Architecture

### Agents

1. **Review Ingestion Agent** (`agents/ingestion_agent.py`)
   - Scrapes Google Play Store reviews
   - Filters by date range
   - Saves raw data for processing

2. **Preprocessing Agent** (`agents/preprocessing_agent.py`)
   - Cleans text (removes spam, emojis, URLs)
   - Detects language
   - Segments sentences
   - Removes duplicates

3. **Topic Discovery Agent** (`agents/topic_discovery_agent.py`)
   - Extracts granular issues and feature requests
   - Uses LLM (GPT-4o-mini) for high-recall extraction
   - Categorizes as "issue" or "request"
   - Includes fallback keyword-based extraction for demo

4. **Topic Canonicalization Agent** (`agents/topic_canonicalization_agent.py`)
   - Maps similar statements to canonical topics
   - Uses semantic embeddings (text-embedding-3-small) for similarity
   - Threshold-based merging (default: 0.75 cosine similarity)
   - Creates new topics if no match exists
   - Generates canonical names using LLM

5. **Topic Memory / Ontology Store** (`ontology/topic_memory.py`)
   - Persistent JSON storage of canonical topics
   - Stores alternate phrasings and merge history
   - Maintains embeddings for similarity matching

6. **Trend Aggregation Agent** (`agents/trend_aggregation_agent.py`)
   - Counts daily topic frequencies
   - Maintains 30-day rolling window
   - Calculates summary statistics

7. **Report Generator Agent** (`agents/report_generator_agent.py`)
   - Generates CSV, Markdown, and JSON reports
   - Includes summary statistics
   - Stores reports in `/output/` folder

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd pulsegen.io
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up OpenAI API key** (optional, for LLM-based extraction):
   ```bash
   export OPENAI_API_KEY="your-api-key-here"
   # On Windows:
   $env:OPENAI_API_KEY="your-api-key-here"
   ```
   
   Note: The system includes fallback methods that work without API keys for demonstration purposes.

## Usage

### Basic Usage

```bash
python main.py --app-url com.swiggy.android --target-date 2024-06-30
```

### Command Line Arguments

- `--app-url`: Google Play Store app URL or app ID (default: `com.swiggy.android`)
- `--target-date`: Target date T in YYYY-MM-DD format (default: today)
- `--start-date`: Start date for review ingestion (default: `2024-06-01`)
- `--ontology-path`: Path to topic memory file (default: `ontology/topic_memory.json`)
- `--output-dir`: Output directory for reports (default: `output`)

### Examples

**Analyze Swiggy reviews up to June 30, 2024**:
```bash
python main.py --app-url com.swiggy.android --target-date 2024-06-30
```

**Analyze Zomato reviews**:
```bash
python main.py --app-url com.application.zomato --target-date 2024-06-30
```

**Custom date range**:
```bash
python main.py --start-date 2024-06-01 --target-date 2024-06-30
```

## Output Format

The system generates trend reports in multiple formats:

### CSV Format (`trend_report_YYYYMMDD.csv`)
- Columns: Topic, Date1, Date2, ..., Date30
- Rows: Each canonical topic with daily frequencies

### Markdown Format (`trend_report_YYYYMMDD.md`)
- Summary statistics table
- Daily topic frequency trends table
- Human-readable format

### JSON Format (`trend_report_YYYYMMDD.json`)
- Structured data with metadata
- Includes summary statistics
- Machine-readable format

### Example Output

```
Topic                          | Jun 1 | Jun 2 | Jun 3 | ... | Jun 30
Delivery partner rude         | 12    | 8     | 15    | ... | 23
Food stale                    | 5     | 7     | 3     | ... | 11
Maps not working properly     | 2     | 4     | 7     | ... | 5
Instamart should be open all night | 1 | 0    | 3     | ... | 4
Bring back 10 minute bolt delivery | 0 | 2    | 1     | ... | 6
```

## Architecture Details

### Topic Consolidation Problem

The system solves the topic consolidation challenge where semantically similar statements must map to the same canonical topic:

- "Delivery guy was rude" → "Delivery partner rude"
- "Delivery partner behaved badly" → "Delivery partner rude"
- "Delivery person was impolite" → "Delivery partner rude"

**Solution**:
1. Generate embeddings for each extracted statement
2. Compare against existing canonical topic embeddings
3. Merge if cosine similarity ≥ threshold (0.75)
4. Create new canonical topic if no match found
5. Store alternate phrasings in topic memory

### Topic Memory Structure

Each canonical topic stores:
- `topic_id`: Unique identifier
- `canonical_name`: Standard name (e.g., "Delivery partner rude")
- `alternate_phrasings`: List of merged phrasings
- `creation_date`: When topic was first created
- `merge_history`: Log of all merges
- `embedding`: Vector representation for similarity matching

## Project Structure

```
pulsegen.io/
│
├── agents/
│   ├── __init__.py
│   ├── ingestion_agent.py
│   ├── preprocessing_agent.py
│   ├── topic_discovery_agent.py
│   ├── topic_canonicalization_agent.py
│   ├── trend_aggregation_agent.py
│   └── report_generator_agent.py
│
├── ontology/
│   ├── __init__.py
│   └── topic_memory.py
│
├── data/
│   ├── raw/          # Raw review data (JSON files)
│   └── processed/    # Processed reviews
│
├── output/           # Generated trend reports
│
├── demo/             # Demo scripts
│
├── main.py           # Main orchestration script
├── requirements.txt  # Python dependencies
└── README.md         # This file
```

## Development Notes

### Mock Data Mode

The current implementation uses mock review data for demonstration. To use real Google Play Store data:

1. Install `google-play-scraper`:
   ```bash
   pip install google-play-scraper
   ```

2. Update `agents/ingestion_agent.py`:
   - Uncomment the scraping code in `fetch_reviews_for_date()`
   - Replace `_get_mock_reviews()` with actual API calls

### API Integration

The system is designed to work with or without OpenAI API:

- **With API**: Uses GPT-4o-mini for topic extraction and canonical name generation, text-embedding-3-small for embeddings
- **Without API**: Falls back to keyword-based extraction and simple text matching

### Customization

- **Similarity Threshold**: Adjust `similarity_threshold` in `TopicCanonicalizationAgent` (default: 0.75)
- **Window Size**: Change `window_days` in `TrendAggregationAgent` (default: 30)
- **Extraction Model**: Modify `model` parameter in `TopicDiscoveryAgent` (default: "gpt-4o-mini")
- **Embedding Model**: Change `embedding_model` in `TopicCanonicalizationAgent` (default: "text-embedding-3-small")

## Evaluation Goals

- ✅ **High Recall**: System prioritizes finding all relevant topics over precision
- ✅ **Minimal Fragmentation**: Semantic similarity prevents duplicate topics
- ✅ **Clear Trends**: 30-day rolling window shows emerging patterns
- ✅ **Product Manager Friendly**: Clear, actionable topic names and trends

## Limitations

1. **Mock Data**: Current implementation uses mock reviews for demonstration
2. **API Dependency**: Best results require OpenAI API access (has fallbacks)
3. **Language**: Primarily designed for English reviews (language detection included)
4. **Rate Limits**: Production use may require API rate limiting and caching

## Future Enhancements

- [ ] Integration with real Google Play Store scraper
- [ ] Multi-language support with translation
- [ ] Advanced caching and rate limiting
- [ ] Visualization dashboard
- [ ] Topic sentiment analysis
- [ ] Automatic alerting for trending issues

## License

[Add your license here]

## Contributors

[Add contributors here]

