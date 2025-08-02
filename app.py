from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import os
import pandas as pd
import matplotlib.pyplot as plt
from io import BytesIO
import base64
from textblob import TextBlob
from wordcloud import WordCloud
import tweepy
import instaloader
import facebook_scraper
import nltk
from nltk.corpus import stopwords
import networkx as nx
from collections import Counter
import seaborn as sns
import datetime

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.urandom(24)

# Configure social media API keys (you should use environment variables in production)
TWITTER_API_KEY = 'your_twitter_api_key'
TWITTER_API_SECRET = 'your_twitter_api_secret'
TWITTER_ACCESS_TOKEN = 'your_twitter_access_token'
TWITTER_ACCESS_SECRET = 'your_twitter_access_secret'

# Initialize NLTK
nltk.download('punkt')
nltk.download('stopwords')

class SocialMediaAnalyzer:
    def __init__(self):
        self.data = None
        self.platform = None
        self.stop_words = set(stopwords.words('english'))
        self.custom_stopwords = {'http', 'https', 'com', 'www', 'rt', 'amp'}

    def load_from_file(self, file):
        """Load data from uploaded file"""
        try:
            if file.filename.endswith('.csv'):
                self.data = pd.read_csv(file)
            elif file.filename.endswith('.json'):
                self.data = pd.read_json(file)
            else:
                return False
            
            self._preprocess_data()
            return True
        except Exception as e:
            print(f"Error loading file: {str(e)}")
            return False

    def load_from_twitter(self, handle, count=200):
        """Fetch data from Twitter handle"""
        try:
            auth = tweepy.OAuthHandler(TWITTER_API_KEY, TWITTER_API_SECRET)
            auth.set_access_token(TWITTER_ACCESS_TOKEN, TWITTER_ACCESS_SECRET)
            api = tweepy.API(auth)
            
            tweets = []
            for tweet in tweepy.Cursor(api.user_timeline, screen_name=handle, tweet_mode="extended").items(count):
                tweet_data = {
                    'created_at': tweet.created_at,
                    'text': tweet.full_text,
                    'retweet_count': tweet.retweet_count,
                    'favorite_count': tweet.favorite_count,
                    'user_screen_name': tweet.user.screen_name,
                    'hashtags': [hashtag['text'] for hashtag in tweet.entities['hashtags']],
                    'mentions': [mention['screen_name'] for mention in tweet.entities['user_mentions']]
                }
                tweets.append(tweet_data)
            
            self.data = pd.DataFrame(tweets)
            self.platform = 'Twitter'
            self._preprocess_data()
            return True
        except Exception as e:
            print(f"Error fetching Twitter data: {str(e)}")
            return False

    def load_from_instagram(self, handle, count=50):
        """Fetch data from Instagram handle"""
        try:
            loader = instaloader.Instaloader()
            profile = instaloader.Profile.from_username(loader.context, handle)
            
            posts = []
            for post in profile.get_posts():
                if len(posts) >= count:
                    break
                
                post_data = {
                    'timestamp': post.date,
                    'text': post.caption,
                    'like_count': post.likes,
                    'comment_count': post.comments,
                    'hashtags': post.caption_hashtags,
                    'mentions': post.caption_mentions
                }
                posts.append(post_data)
            
            self.data = pd.DataFrame(posts)
            self.platform = 'Instagram'
            self._preprocess_data()
            return True
        except Exception as e:
            print(f"Error fetching Instagram data: {str(e)}")
            return False

    def _preprocess_data(self):
        """Clean and prepare the data for analysis"""
        if self.data is None:
            return
        
        # Convert dates to datetime objects
        if 'created_at' in self.data.columns:
            self.data['created_at'] = pd.to_datetime(self.data['created_at'])
        elif 'timestamp' in self.data.columns:
            self.data['created_at'] = pd.to_datetime(self.data['timestamp'])
        
        if 'created_at' in self.data.columns:
            self.data['date'] = self.data['created_at'].dt.date
            self.data['hour'] = self.data['created_at'].dt.hour
        
        # Add text length column
        if 'text' in self.data.columns:
            self.data['text_length'] = self.data['text'].apply(len)

    def detect_platform(self):
        """Identify which social media platform the data comes from"""
        if self.data is None:
            return None
        
        if 'retweet_count' in self.data.columns:
            self.platform = 'Twitter'
        elif 'like_count' in self.data.columns and 'comment_count' in self.data.columns:
            self.platform = 'Instagram'
        elif 'likes' in self.data.columns and 'comments' in self.data.columns:
            self.platform = 'Facebook'
        else:
            self.platform = 'Unknown'
        
        return self.platform

    def get_basic_stats(self):
        """Get basic statistics about the data"""
        if self.data is None:
            return None
        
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
        
        if self.platform == 'Twitter':
            stats['platform_specific'] = {
                'avg_retweets': round(self.data['retweet_count'].mean(), 2),
                'avg_favorites': round(self.data['favorite_count'].mean(), 2)
            }
        elif self.platform == 'Instagram':
            stats['platform_specific'] = {
                'avg_likes': round(self.data['like_count'].mean(), 2),
                'avg_comments': round(self.data['comment_count'].mean(), 2)
            }
        
        return stats

    def analyze_sentiment(self):
        """Perform sentiment analysis on the text content"""
        if self.data is None or 'text' not in self.data.columns:
            return None
        
        def get_sentiment(text):
            analysis = TextBlob(str(text))
            return analysis.sentiment.polarity
        
        self.data['sentiment'] = self.data['text'].apply(get_sentiment)
        
        def sentiment_category(score):
            if score > 0.1:
                return 'Positive'
            elif score < -0.1:
                return 'Negative'
            else:
                return 'Neutral'
        
        self.data['sentiment_category'] = self.data['sentiment'].apply(sentiment_category)
        
        sentiment_counts = self.data['sentiment_category'].value_counts().to_dict()
        return sentiment_counts

    def generate_wordcloud(self):
        """Generate a word cloud from the text content"""
        if self.data is None or 'text' not in self.data.columns:
            return None
        
        all_text = ' '.join(self.data['text'].astype(str))
        wordcloud = WordCloud(width=800, height=400, 
                             background_color='white',
                             stopwords=self.stop_words.union(self.custom_stopwords)).generate(all_text)
        
        img = BytesIO()
        wordcloud.to_image().save(img, format='PNG')
        img.seek(0)
        return base64.b64encode(img.getvalue()).decode('utf-8')

    def plot_temporal_activity(self):
        """Plot posting activity over time"""
        if self.data is None or 'created_at' not in self.data.columns:
            return None
        
        # Posts by date
        posts_by_date = self.data.groupby('date').size()
        
        plt.figure(figsize=(10, 5))
        posts_by_date.plot()
        plt.title('Posts Over Time')
        plt.ylabel('Number of Posts')
        
        img = BytesIO()
        plt.savefig(img, format='png')
        plt.close()
        img.seek(0)
        return base64.b64encode(img.getvalue()).decode('utf-8')

    def plot_engagement(self):
        """Plot engagement metrics"""
        if self.data is None:
            return None
        
        plt.figure(figsize=(10, 5))
        
        if self.platform == 'Twitter' and 'retweet_count' in self.data.columns:
            self.data.set_index('created_at')['retweet_count'].plot()
            plt.title('Retweets Over Time')
            plt.ylabel('Retweet Count')
        elif self.platform == 'Instagram' and 'like_count' in self.data.columns:
            self.data.set_index('created_at')['like_count'].plot()
            plt.title('Likes Over Time')
            plt.ylabel('Like Count')
        
        img = BytesIO()
        plt.savefig(img, format='png')
        plt.close()
        img.seek(0)
        return base64.b64encode(img.getvalue()).decode('utf-8')

# Flask Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['GET', 'POST'])
def analyze():
    if request.method == 'POST':
        session.clear()
        
        analyzer = SocialMediaAnalyzer()
        source_type = request.form.get('source_type')
        
        if source_type == 'file':
            file = request.files.get('data_file')
            if file and file.filename != '':
                if analyzer.load_from_file(file):
                    session['analyzer_data'] = analyzer.data.to_json()
                    session['platform'] = analyzer.detect_platform()
                    return redirect(url_for('results'))
        
        elif source_type == 'handle':
            platform = request.form.get('platform')
            handle = request.form.get('social_handle')
            count = int(request.form.get('post_count', 100))
            
            if platform == 'twitter':
                success = analyzer.load_from_twitter(handle, count)
            elif platform == 'instagram':
                success = analyzer.load_from_instagram(handle, count)
            
            if success:
                session['analyzer_data'] = analyzer.data.to_json()
                session['platform'] = analyzer.platform
                return redirect(url_for('results'))
        
        return render_template('analyze.html', error="Failed to load data")
    
    return render_template('analyze.html')

@app.route('/results')
def results():
    if 'analyzer_data' not in session:
        return redirect(url_for('index'))
    
    analyzer = SocialMediaAnalyzer()
    analyzer.data = pd.read_json(session['analyzer_data'])
    analyzer.platform = session['platform']
    
    # Perform analyses
    basic_stats = analyzer.get_basic_stats()
    sentiment = analyzer.analyze_sentiment()
    wordcloud = analyzer.generate_wordcloud()
    temporal_plot = analyzer.plot_temporal_activity()
    engagement_plot = analyzer.plot_engagement()
    
    return render_template('results.html',
                         basic_stats=basic_stats,
                         sentiment=sentiment,
                         wordcloud=wordcloud,
                         temporal_plot=temporal_plot,
                         engagement_plot=engagement_plot,
                         platform=analyzer.platform)

if __name__ == '__main__':
    app.run(debug=True)