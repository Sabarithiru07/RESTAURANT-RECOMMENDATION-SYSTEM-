import re
from collections import Counter


class SimpleTextBlob:
    """Lightweight polarity scorer without NLTK corpus dependency"""
    
    POSITIVE = {
        'amazing': 0.9, 'excellent': 0.9, 'fantastic': 0.9, 'wonderful': 0.85,
        'delicious': 0.85, 'outstanding': 0.9, 'perfect': 0.85, 'great': 0.7,
        'love': 0.8, 'best': 0.85, 'incredible': 0.9, 'superb': 0.9, 'tasty': 0.75,
        'fresh': 0.6, 'friendly': 0.65, 'cozy': 0.6, 'authentic': 0.65,
        'recommend': 0.75, 'exceptional': 0.9, 'good': 0.5, 'nice': 0.55,
        'beautiful': 0.7, 'lovely': 0.7, 'brilliant': 0.85, 'magnificent': 0.9,
        'divine': 0.9, 'sublime': 0.9, 'exquisite': 0.85, 'delightful': 0.8,
        'charming': 0.7, 'phenomenal': 0.9, 'flawless': 0.9, 'satisfying': 0.7,
        'refreshing': 0.65, 'crispy': 0.6, 'creamy': 0.6, 'tender': 0.6,
        'hearty': 0.6, 'solid': 0.5, 'consistent': 0.55, 'welcoming': 0.65,
    }
    NEGATIVE = {
        'terrible': -0.9, 'awful': -0.9, 'horrible': -0.9, 'disgusting': -0.9,
        'worst': -0.9, 'bad': -0.65, 'poor': -0.65, 'disappointing': -0.7,
        'rude': -0.75, 'slow': -0.45, 'cold': -0.5, 'stale': -0.65,
        'overpriced': -0.6, 'dirty': -0.8, 'mediocre': -0.5, 'bland': -0.6,
        'undercooked': -0.7, 'average': -0.2, 'okay': 0.1, 'nothing': -0.3,
        'disappointed': -0.7, 'disgusted': -0.85, 'gross': -0.8, 'nasty': -0.85,
        'horrible': -0.9, 'awful': -0.9, 'waste': -0.7, 'avoid': -0.75,
        'never': -0.3, 'hate': -0.85, 'unacceptable': -0.8, 'inedible': -0.9,
    }
    INTENSIFIERS = {'very': 1.3, 'really': 1.2, 'absolutely': 1.4, 'extremely': 1.4, 'quite': 1.1, 'so': 1.15}
    NEGATORS = {'not', "n't", 'no', 'never', 'neither', 'nor'}

    def polarity(self, text):
        words = text.lower().split()
        scores = []
        i = 0
        while i < len(words):
            w = re.sub(r'[^\w]', '', words[i])
            if not w:
                i += 1
                continue
            multiplier = 1.0
            # Check for negation in previous 3 words
            prev = [re.sub(r'[^\w]', '', words[j]) for j in range(max(0, i-3), i)]
            if any(p in self.NEGATORS for p in prev):
                multiplier = -0.7
            # Check for intensifier right before
            if i > 0:
                pw = re.sub(r'[^\w]', '', words[i-1])
                if pw in self.INTENSIFIERS:
                    multiplier *= self.INTENSIFIERS[pw]
            if w in self.POSITIVE:
                scores.append(self.POSITIVE[w] * multiplier)
            elif w in self.NEGATIVE:
                scores.append(self.NEGATIVE[w] * multiplier)
            i += 1
        if not scores:
            return 0.0
        return max(-1.0, min(1.0, sum(scores) / (len(scores) ** 0.5)))


_blob = SimpleTextBlob()


class SentimentAnalyzer:
    """NLP-based sentiment analysis"""

    def analyze(self, text):
        if not text or not text.strip():
            return {'sentiment': 'neutral', 'score': 0.0, 'subjectivity': 0.5, 'keywords': []}

        cleaned = self._preprocess(text)
        polarity = _blob.polarity(cleaned)

        if polarity > 0.1:
            sentiment = 'positive'
        elif polarity < -0.1:
            sentiment = 'negative'
        else:
            sentiment = 'neutral'

        keywords = self._extract_keywords(cleaned)

        return {
            'sentiment': sentiment,
            'score': round(polarity, 4),
            'subjectivity': 0.5,
            'keywords': keywords
        }

    def _preprocess(self, text):
        text = text.lower()
        text = re.sub(r"n't", " not", text)
        text = re.sub(r"[^\w\s']", ' ', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def _extract_keywords(self, text):
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to',
            'for', 'of', 'with', 'is', 'was', 'are', 'were', 'be', 'been',
            'have', 'has', 'had', 'do', 'did', 'will', 'would', 'could',
            'should', 'may', 'might', 'this', 'that', 'these', 'those',
            'i', 'we', 'you', 'he', 'she', 'they', 'it', 'my', 'our',
            'your', 'his', 'her', 'their', 'very', 'so', 'just', 'really',
            'not', 'no', 'never', 'also', 'too', 'even', 'here', 'there'
        }
        words = [w for w in text.split() if w not in stop_words and len(w) > 3]
        counter = Counter(words)
        return [w for w, _ in counter.most_common(8)]

    def batch_analyze(self, reviews):
        if not reviews:
            return {
                'avg_score': 0.0,
                'positive_pct': 0.0,
                'negative_pct': 0.0,
                'neutral_pct': 0.0,
                'common_keywords': []
            }

        results = [self.analyze(r) for r in reviews]
        scores = [r['score'] for r in results]
        sentiments = [r['sentiment'] for r in results]
        all_keywords = []
        for r in results:
            all_keywords.extend(r['keywords'])

        total = len(results)
        pos = sentiments.count('positive')
        neg = sentiments.count('negative')
        neu = sentiments.count('neutral')

        keyword_counter = Counter(all_keywords)
        common = [w for w, _ in keyword_counter.most_common(10)]

        return {
            'avg_score': round(sum(scores) / total, 4),
            'positive_pct': round(pos / total * 100, 1),
            'negative_pct': round(neg / total * 100, 1),
            'neutral_pct': round(neu / total * 100, 1),
            'common_keywords': common
        }

    def summarize_reviews(self, reviews, max_sentences=2):
        if not reviews:
            return "No reviews available yet."

        # Score sentences by sentiment strength
        all_sentences = []
        for review in reviews:
            # Simple sentence split
            sentences = re.split(r'[.!?]+', review)
            for s in sentences:
                s = s.strip()
                if len(s) > 20:
                    score = abs(_blob.polarity(self._preprocess(s)))
                    all_sentences.append((s, score))

        if not all_sentences:
            return reviews[0][:200] if reviews else "No summary available."

        all_sentences.sort(key=lambda x: x[1], reverse=True)
        top = all_sentences[:max_sentences]
        summary = '. '.join(s[0] for s in top)
        if len(summary) > 300:
            summary = summary[:300] + '...'
        return summary
