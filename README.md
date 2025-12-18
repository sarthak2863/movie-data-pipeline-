# Movie Data Pipeline

## Overview
This project implements an end-to-end ETL pipeline using MovieLens data and the OMDb API.
The pipeline extracts movie and rating data, enriches movies with external metadata,
normalizes genres, and stores everything in a SQLite database for analytics.

## Tech Stack
- Python
- Pandas
- Requests
- SQLAlchemy
- SQLite
- OMDb API

## Project Structure
movie-data-pipeline/
├── etl.py
├── schema.sql
├── queries.sql
├── README.md
└── data/
    ├── movies.csv
    └── ratings.csv

## How to Run
1. Install dependencies:
   pip install pandas requests sqlalchemy

2. Add your OMDb API key in etl.py

3. Run the pipeline:
   python etl.py

4. Database file movies.db will be created automatically.

## Data Modeling
- Movies and ratings are linked by movie_id
- Genres are normalized into genres and movie_genres tables
- This design avoids duplication and supports analytics efficiently

## Challenges & Solutions
- OMDb API slowness → limited API calls + timeout
- Missing API data → safe null handling
- Performance → subset enrichment

## Future Improvements
- Incremental loads
- Batch API calls
- Workflow orchestration with Airflow
