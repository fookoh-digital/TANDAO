# app/services/analytics.py
from textblob import TextBlob
from wordcloud import WordCloud
import pandas as pd
import matplotlib.pyplot as plt
from io import BytesIO
import base64
import nltk
from nltk.corpus import stopwords
from collections import Counter
import networkx as nx
import seaborn as sns
from datetime import datetime

nltk.download('punkt')
nltk.download('stopwords')

class AnalyticsEngine:
    def __init__(self, data, platform):
        self.data = pd.DataFrame(data)
        self.platform = platform
        self.stop_words = set(stopwords.words('english'))
        self.custom_stopwords = {'http', 'https', 'com', 'www', 'rt', 'amp'}

    def _preprocess_data(self):
        if 'created_at' in self.data.columns:
            self.data['created_at'] = pd.to_datetime(self.data['created_at'])
            self.data['date'] = self.data['created_at'].dt.date
            self.data['hour'] = self.data['created_at'].dt.hour
        
        if 'text' in self.data.columns:
            self.data['text_length'] = self.data['text'].apply(len)

    def generate_report(self):
        self._preprocess_data()
        
        return {
            'basic_stats': self._get_basic_stats(),
            'sentiment': self._analyze_sentiment(),
            'wordcloud': self._generate_wordcloud(),
            'temporal_activity': self._plot_temporal_activity(),
            'engagement': self._plot_engagement(),
            'hashtags': self._analyze_hashtags() if self.platform == 'twitter' else None,
            'network': self._analyze_network() if self.platform == 'twitter' else None
        }

    def _get_basic_stats(self):
        stats = {
            'total_posts': len(self.data),
            'date_range': None,
            'avg_text_length': None,
            'platform_specific': {}
        }
        
        if 'created_at' in self.data.columns:
            stats['date_range'] = {
                'start': self.data['created_at'].min().strftime('%Y-%m-%d'),
                'end': self.data['created_at'].max().strftime('%Y-%m-%d')
            }
        
        if 'text_length' in self.data.columns:
            stats['avg_text_length'] = round(self.data['text_length'].mean(), 2)
        
        if self.platform == 'twitter' and 'retweet_count' in self.data.columns:
            stats['platform_specific']['avg_retweets'] = round(self.data['retweet_count'].mean(), 2)
            stats['platform_specific']['avg_favorites'] = round(self.data['favorite_count'].mean(), 2)
        
        return stats

    def _analyze_sentiment(self):
        def get_sentiment(text):
            analysis = TextBlob(str(text))
            return analysis.sentiment.polarity
        
        self.data['sentiment'] = self.data['text'].apply(get_sentiment)
        
        sentiment_counts = {
            'positive': len(self.data[self.data['sentiment'] > 0.1]),
            'neutral': len(self.data[(self.data['sentiment'] >= -0.1) & (self.data['sentiment'] <= 0.1)]),
            'negative': len(self.data[self.data['sentiment'] < -0.1])
        }
        
        return sentiment_counts

    def _generate_wordcloud(self):
        all_text = ' '.join(self.data['text'].astype(str))
        wordcloud = WordCloud(
            width=800,
            height=400,
            background_color='white',
            stopwords=self.stop_words.union(self.custom_stopwords)
        ).generate(all_text)
        
        img = BytesIO()
        wordcloud.to_image().save(img, format='PNG')
        return base64.b64encode(img.getvalue()).decode('utf-8')

    def _plot_temporal_activity(self):
        if 'created_at' not in self.data.columns:
            return None
            
        posts_by_date = self.data.groupby('date').size()
        plt.figure(figsize=(10, 5))
        posts_by_date.plot()
        plt.title('Posts Over Time')
        plt.ylabel('Number of Posts')
        
        img = BytesIO()
        plt.savefig(img, format='png')
        plt.close()
        return base64.b64encode(img.getvalue()).decode('utf-8')

    def _plot_engagement(self):
        plt.figure(figsize=(10, 5))
        
        if self.platform == 'twitter' and 'retweet_count' in self.data.columns:
            self.data.set_index('created_at')['retweet_count'].plot()
            plt.title('Retweets Over Time')
            plt.ylabel('Retweet Count')
        elif self.platform == 'instagram' and 'like_count' in self.data.columns:
            self.data.set_index('created_at')['like_count'].plot()
            plt.title('Likes Over Time')
            plt.ylabel('Like Count')
        
        img = BytesIO()
        plt.savefig(img, format='png')
        plt.close()
        return base64.b64encode(img.getvalue()).decode('utf-8')