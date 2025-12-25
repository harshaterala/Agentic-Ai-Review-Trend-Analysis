# Demo Script for App Store Review Trend Analysis

This document provides a step-by-step script for demonstrating the Agentic AI pipeline.

## Prerequisites

1. Ensure all dependencies are installed: `pip install -r requirements.txt`
2. Set OpenAI API key (optional): `export OPENAI_API_KEY="your-key"`
3. Navigate to project directory: `cd pulsegen.io`

## Demo Scenario

We'll analyze Swiggy app reviews from June 1, 2024 to June 30, 2024, generating a 30-day trend analysis.

## Step 1: Basic Run

```bash
python main.py --app-url com.swiggy.android --target-date 2024-06-30
```

**Expected Output**:
- Progress messages for each agent
- Summary of reviews processed
- Number of topics discovered
- Report file paths

## Step 2: Check Generated Reports

After running, check the output directory:

```bash
ls output/
# Should show:
# - trend_report_20240630.csv
# - trend_report_20240630.md
# - trend_report_20240630.json
```

## Step 3: View Markdown Report

```bash
cat output/trend_report_20240630.md
# Or open in a markdown viewer
```

**What to highlight**:
- Summary statistics table showing total mentions per topic
- Daily frequency trends showing how topics evolved
- Clear, actionable topic names (e.g., "Delivery partner rude")

## Step 4: View Topic Memory

```bash
cat ontology/topic_memory.json
```

**What to highlight**:
- Canonical topic names
- Alternate phrasings that were merged
- Merge history showing topic evolution
- Embeddings (if API key was used)

## Step 5: Run with Different App

```bash
python main.py --app-url com.application.zomato --target-date 2024-06-30
```

**What to highlight**:
- Same pipeline works for different apps
- Topic memory persists across runs
- New topics are discovered automatically

## Step 6: Demonstrate Topic Consolidation

Show how similar phrasings map to same topic:
- "Delivery guy was rude" → "Delivery partner rude"
- "Delivery partner behaved badly" → "Delivery partner rude"
- "Delivery person was impolite" → "Delivery partner rude"

Check `ontology/topic_memory.json` to see alternate phrasings.

## Step 7: Show Incremental Processing

Run twice with same date range:

```bash
# First run
python main.py --target-date 2024-06-30

# Second run (should reuse existing topics)
python main.py --target-date 2024-06-30
```

**What to highlight**:
- Topic memory persists
- Existing topics are reused
- New topics are added incrementally

## Key Features to Demonstrate

### 1. Agentic Architecture
- Show how each agent has a specific responsibility
- Point out the modular design in `agents/` directory

### 2. Semantic Topic Consolidation
- Explain how embeddings are used for similarity
- Show cosine similarity threshold (0.75)
- Demonstrate merge vs. new topic creation

### 3. High Recall Extraction
- Explain how LLM-based extraction finds more topics
- Show that fallback still works without API

### 4. Persistent Topic Memory
- Show topic_memory.json structure
- Explain how topics evolve over time
- Demonstrate alternate phrasings storage

### 5. Trend Analysis
- Show 30-day rolling window
- Point out daily frequency tracking
- Highlight summary statistics

## Troubleshooting

### Issue: No API key available
**Solution**: System uses fallback methods. Demo still works but with keyword-based extraction.

### Issue: Mock data seems limited
**Solution**: This is intentional for demo. In production, real scraper would be used.

### Issue: Import errors
**Solution**: Ensure virtual environment is activated and dependencies are installed.

## Video Recording Tips

1. **Start with architecture overview** (2 min)
   - Show project structure
   - Explain agent responsibilities
   
2. **Run the pipeline** (3 min)
   - Show command execution
   - Highlight progress messages
   
3. **Examine outputs** (3 min)
   - Show markdown report
   - Explain topic consolidation
   - Show topic memory structure
   
4. **Demonstrate features** (2 min)
   - Topic consolidation examples
   - Incremental processing
   - Different apps

**Total time: ~10 minutes**

## Next Steps for Production

1. Integrate real Google Play Store scraper
2. Add API rate limiting and caching
3. Implement visualization dashboard
4. Add alerting for trending issues
5. Support multi-language reviews

