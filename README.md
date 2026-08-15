# TasteSense — Restaurant Recommendation System

AI-powered restaurant recommendation system using NLP sentiment analysis and content-based filtering.

## Features
- 🧠 **NLP Sentiment Analysis**: Analyzes review text to classify sentiment as positive, negative, or neutral
- 📊 **Content-Based Filtering**: Ranks restaurants using weighted composite scoring (sentiment + ratings + preferences)
- 🎯 **Personalized Recommendations**: Filter by cuisine, price range, and minimum rating
- 🔴 **Live Sentiment Demo**: Real-time sentiment analysis as you type
- 💬 **Review Submission**: Add reviews with instant sentiment classification
- 📱 **Responsive UI**: Dark-themed, elegant interface with Font Awesome icons

## Setup

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

Visit http://127.0.0.1:8000

## Architecture

### NLP Pipeline
- **Lexicon-based scoring**: Custom weighted word lexicon with intensifier and negation handling
- **Keyword extraction**: Stop-word filtered frequency analysis
- **Review summarization**: Sentiment-strength ranked sentence extraction

### Recommendation Engine
- **Composite Score** = Rating (40%) + Sentiment (40%) + Review Volume (20%)
- **Content Filtering**: Cuisine, price range, minimum rating preferences
- **Tag Matching**: Bonus scoring for preferred restaurant attributes

## Tech Stack
- **Backend**: Django 4.2, Python 3.10+
- **NLP**: Custom lexicon analyzer + TextBlob
- **Database**: SQLite (dev), PostgreSQL-ready
- **Frontend**: Vanilla HTML/CSS/JS, Font Awesome 6
