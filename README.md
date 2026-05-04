# Instagram Post Analysis

Production-ready, beginner-friendly Python project for analyzing Instagram post performance.

## Features

- Loads and preprocesses Instagram post data from CSV
- Calculates engagement rate and total interactions
- Extracts hashtags and analyzes top hashtag frequency
- Finds best posting times by hour and day
- Analyzes caption length versus engagement rate
- Builds a regression model to predict likes
- Saves insights to a text report
- Saves visualizations as PNG files

## Project Structure

```
instagram-post-analysis/
├── main.py
├── data_loader.py
├── analysis.py
├── visualization.py
├── model.py
├── utils.py
├── requirements.txt
├── README.md
├── data/
│   └── instagram_posts_sample.csv
└── output/
    ├── insights.txt
    └── plots/
        ├── likes_vs_comments.png
        ├── hashtag_frequency.png
        └── engagement_over_time.png
```

## Dataset Format

The CSV file uses these columns:

- post_id
- caption
- hashtags
- likes
- comments
- shares
- saves
- timestamp

## How to Run

### 1) Open terminal in project folder

```bash
cd "c:\Users\Mathew Sunil\Social_media_project\instagram-post-analysis"
.venv\Scripts\Activate.ps1
python main.py
```

### 2) Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3) Install dependencies

```bash
pip install -r requirements.txt
```

### 4) Run the project

```bash
python main.py
```

## One-Click Run

### macOS (double-click)

1. In Finder, open the project folder.
2. Double-click `run.command`.

This will automatically:

- Create `.venv` if needed
- Install dependencies (only when first run or when `requirements.txt` changes)
- Run the project

### Terminal (single command)

```bash
./run.sh
```

## Outputs

After running, you will get:

- Console insights and model metrics
- Saved report at `output/insights.txt`
- Saved plots inside `output/plots/`

## Notes

- If `data/instagram_posts_sample.csv` is missing, the project auto-generates dummy data.
- No external APIs are required.