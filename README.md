<<<<<<< HEAD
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
=======
# RESTAURANT-RECOMMENDATION-SYSTEM-

The Restaurant Recommendation System is a content-based filtering engine that ranks restaurants using a combination of sentiment analysis, user preferences, ratings, and review data. It processes restaurants by filtering based on cuisine, price range, and minimum ratings, then calculates a composite score for each restaurant that considers normalized average rating, sentiment score derived from customer reviews, and a review volume bonus. Sentiment is analyzed using a lightweight NLP module that assigns polarity scores to words, accounts for negations and intensifiers, and determines overall positive, negative, or neutral sentiment. The system also extracts keywords from reviews to identify commonly mentioned aspects of a restaurant. Scores are further adjusted by matching user-specified tags or preferences, boosting restaurants that align with the user’s interests. The recommender supports batch sentiment analysis, updating each restaurant’s average sentiment, rating, and review counts, and can generate concise textual summaries highlighting key sentiments from reviews. By integrating ratings, textual sentiment, and personalized preferences, the system provides ranked restaurant recommendations along with explanatory summaries, enabling users to make informed dining decisions based on both quantitative and qualitative data.

<img width="1347" height="643" alt="RESTAURANT RECOMMENDATIONS SYSTEM_20260406_1987314339255079725" 
  src="https://github.com/user-attachments/assets/718e6009-6ae4-4ed9-a2d6-6bb0b7362769" />
  
<img width="1359" height="645" alt="RESTAURANT RECOMMENDATIONS SYSTEM_20260406_1234999304079962583" src="https://github.com/user-attachments/assets/6b686dfb-a954-4dde-af60-d56393d2d1c1" />

<img width="1357" height="644" alt="RESTAURANT RECOMMENDATIONS SYSTEM_20260406_3928867678710875714" src="https://github.com/user-attachments/assets/a45f79e0-3a3e-4528-aea4-06184c1bf14a" />
<img width="1358" height="644" alt="RESTAURANT RECOMMENDATIONS SYSTEM_20260406_1490775332400435858" src="https://github.com/user-attachments/assets/92e44022-7a9a-4b3d-a70e-3335bca9db17" />

<img width="1342" height="644" alt="RESTAURANT RECOMMENDATIONS SYSTEM_20260406_4796446543598393511" src="https://github.com/user-attachments/assets/eeea1181-cc21-4bab-8da5-e9407de7d7fc" />

>>>>>>> c658f4a318c5aa796f27d914389632320cb0f143
