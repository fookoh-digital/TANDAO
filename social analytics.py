import os
import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from textblob import TextBlob
from wordcloud import WordCloud
from collections import Counter
from datetime import datetime
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
import networkx as nx
from sklearn.feature_extraction.text import CountVectorizer

# Download NLTK resources
nltk.download('punkt')
nltk.download('stopwords')

class SocialMediaAnalytics:
    def __init__(self):
        self.data = None
        self.stop_words = set(stopwords.words('english'))
        self.custom_stopwords = {'http', 'https', 'com', 'www', 'rt', 'amp'}
        self.platform = None
        
    def load_data(self, file_path):
        """Load social media data from JSON or CSV file"""
        try:
            if file_path.endswith('.json'):
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                self.data = pd.json_normalize(data)
            elif file_path.endswith('.csv'):
                self.data = pd.read_csv(file_path)
            else:
                print("Unsupported file format. Please use JSON or CSV.")
                return False
            
            print(f"Successfully loaded {len(self.data)} records.")
            return True
        except Exception as e:
            print(f"Error loading file: {str(e)}")
            return False
    
    def preprocess_data(self):
        """Clean and prepare the data for analysis"""
        if self.data is None:
            print("No data loaded. Please load data first.")
            return
        
        print("\nPreprocessing data...")
        
        # Handle missing values
        self.data = self.data.dropna(subset=['text'])
        
        # Convert dates to datetime objects
        if 'created_at' in self.data.columns:
            self.data['created_at'] = pd.to_datetime(self.data['created_at'])
            self.data['date'] = self.data['created_at'].dt.date
            self.data['hour'] = self.data['created_at'].dt.hour
        
        # Add text length column
        self.data['text_length'] = self.data['text'].apply(len)
        
        print("Data preprocessing complete.")
    
    def detect_platform(self):
        """Identify which social media platform the data comes from"""
        if self.data is None:
            print("No data loaded. Please load data first.")
            return
        
        if 'retweet_count' in self.data.columns:
            self.platform = 'Twitter'
        elif 'likes' in self.data.columns and 'comments' in self.data.columns:
            self.platform = 'Facebook'
        elif 'like_count' in self.data.columns and 'comment_count' in self.data.columns:
            self.platform = 'Instagram'
        else:
            self.platform = 'Unknown'
        
        print(f"Detected platform: {self.platform}")
        return self.platform
    
    def basic_stats(self):
        """Display basic statistics about the data"""
        if self.data is None:
            print("No data loaded. Please load data first.")
            return
        
        print("\nBasic Statistics:")
        print("----------------")
        print(f"Total posts: {len(self.data)}")
        
        if 'user.screen_name' in self.data.columns:
            unique_users = self.data['user.screen_name'].nunique()
            print(f"Unique users: {unique_users}")
        
        if 'created_at' in self.data.columns:
            date_range = (self.data['created_at'].min(), self.data['created_at'].max())
            print(f"Date range: {date_range[0]} to {date_range[1]}")
        
        if 'text_length' in self.data.columns:
            avg_length = self.data['text_length'].mean()
            print(f"Average post length: {avg_length:.2f} characters")
        
        if self.platform == 'Twitter':
            print("\nTwitter-specific metrics:")
            avg_retweets = self.data['retweet_count'].mean()
            avg_favorites = self.data['favorite_count'].mean()
            print(f"Average retweets: {avg_retweets:.2f}")
            print(f"Average favorites: {avg_favorites:.2f}")
        
        elif self.platform == 'Facebook':
            print("\nFacebook-specific metrics:")
            avg_likes = self.data['likes'].mean()
            avg_comments = self.data['comments'].mean()
            print(f"Average likes: {avg_likes:.2f}")
            print(f"Average comments: {avg_comments:.2f}")
        
        elif self.platform == 'Instagram':
            print("\nInstagram-specific metrics:")
            avg_likes = self.data['like_count'].mean()
            avg_comments = self.data['comment_count'].mean()
            print(f"Average likes: {avg_likes:.2f}")
            print(f"Average comments: {avg_comments:.2f}")
    
    def sentiment_analysis(self):
        """Perform sentiment analysis on the text content"""
        if self.data is None:
            print("No data loaded. Please load data first.")
            return
        
        print("\nPerforming sentiment analysis...")
        
        def get_sentiment(text):
            analysis = TextBlob(text)
            return analysis.sentiment.polarity
        
        self.data['sentiment'] = self.data['text'].apply(get_sentiment)
        
        # Categorize sentiment
        def sentiment_category(score):
            if score > 0.1:
                return 'Positive'
            elif score < -0.1:
                return 'Negative'
            else:
                return 'Neutral'
        
        self.data['sentiment_category'] = self.data['sentiment'].apply(sentiment_category)
        
        # Display results
        sentiment_counts = self.data['sentiment_category'].value_counts()
        print("\nSentiment Distribution:")
        print(sentiment_counts)
        
        # Plot sentiment distribution
        plt.figure(figsize=(8, 6))
        sns.countplot(x='sentiment_category', data=self.data, order=['Positive', 'Neutral', 'Negative'])
        plt.title('Sentiment Distribution')
        plt.show()
    
    def engagement_analysis(self):
        """Analyze engagement metrics"""
        if self.data is None:
            print("No data loaded. Please load data first.")
            return
        
        if self.platform == 'Twitter':
            # Identify top performing tweets
            top_tweets = self.data.nlargest(5, 'retweet_count')[['text', 'retweet_count', 'favorite_count']]
            print("\nTop Tweets by Retweets:")
            print(top_tweets)
            
            # Plot engagement over time
            if 'created_at' in self.data.columns:
                plt.figure(figsize=(12, 6))
                self.data.set_index('created_at')['retweet_count'].plot()
                plt.title('Retweets Over Time')
                plt.ylabel('Retweet Count')
                plt.show()
        
        elif self.platform == 'Facebook':
            # Identify top performing posts
            top_posts = self.data.nlargest(5, 'likes')[['text', 'likes', 'comments']]
            print("\nTop Posts by Likes:")
            print(top_posts)
            
            # Plot engagement over time
            if 'created_at' in self.data.columns:
                plt.figure(figsize=(12, 6))
                self.data.set_index('created_at')['likes'].plot()
                plt.title('Likes Over Time')
                plt.ylabel('Like Count')
                plt.show()
        
        elif self.platform == 'Instagram':
            # Identify top performing posts
            top_posts = self.data.nlargest(5, 'like_count')[['text', 'like_count', 'comment_count']]
            print("\nTop Posts by Likes:")
            print(top_posts)
            
            # Plot engagement over time
            if 'created_at' in self.data.columns:
                plt.figure(figsize=(12, 6))
                self.data.set_index('created_at')['like_count'].plot()
                plt.title('Likes Over Time')
                plt.ylabel('Like Count')
                plt.show()
    
    def temporal_analysis(self):
        """Analyze posting patterns over time"""
        if self.data is None or 'created_at' not in self.data.columns:
            print("No datetime data available for temporal analysis.")
            return
        
        print("\nTemporal Analysis:")
        
        # Posts by date
        posts_by_date = self.data.groupby('date').size()
        plt.figure(figsize=(12, 6))
        posts_by_date.plot()
        plt.title('Posts Over Time')
        plt.ylabel('Number of Posts')
        plt.show()
        
        # Posts by hour of day
        posts_by_hour = self.data.groupby('hour').size()
        plt.figure(figsize=(12, 6))
        posts_by_hour.plot(kind='bar')
        plt.title('Posts by Hour of Day')
        plt.ylabel('Number of Posts')
        plt.xlabel('Hour')
        plt.show()
    
    def text_analysis(self):
        """Analyze text content"""
        if self.data is None:
            print("No data loaded. Please load data first.")
            return
        
        print("\nText Analysis:")
        
        # Combine all text
        all_text = ' '.join(self.data['text'].astype(str))
        
        # Generate word cloud
        wordcloud = WordCloud(width=800, height=400, 
                            background_color='white',
                            stopwords=self.stop_words.union(self.custom_stopwords)).generate(all_text)
        
        plt.figure(figsize=(12, 8))
        plt.imshow(wordcloud, interpolation='bilinear')
        plt.axis('off')
        plt.title('Word Cloud of Social Media Posts')
        plt.show()
        
        # Most common words
        words = word_tokenize(all_text.lower())
        filtered_words = [word for word in words if word.isalpha() and 
                         word not in self.stop_words and 
                         word not in self.custom_stopwords]
        
        word_counts = Counter(filtered_words)
        common_words = word_counts.most_common(20)
        
        print("\nTop 20 Most Common Words:")
        for word, count in common_words:
            print(f"{word}: {count}")
        
        # Plot common words
        plt.figure(figsize=(12, 6))
        pd.DataFrame(common_words, columns=['word', 'count']).plot.bar(x='word', y='count')
        plt.title('Top 20 Most Common Words')
        plt.ylabel('Frequency')
        plt.xticks(rotation=45)
        plt.show()
    
    def hashtag_analysis(self):
        """Analyze hashtag usage (primarily for Twitter)"""
        if self.data is None:
            print("No data loaded. Please load data first.")
            return
        
        if 'entities.hashtags' not in self.data.columns:
            print("No hashtag data available.")
            return
        
        print("\nHashtag Analysis:")
        
        # Extract hashtags
        hashtags = []
        for tags in self.data['entities.hashtags']:
            if isinstance(tags, list):
                for tag in tags:
                    if isinstance(tag, dict) and 'text' in tag:
                        hashtags.append(tag['text'].lower())
        
        if not hashtags:
            print("No hashtags found in the data.")
            return
        
        # Count hashtag frequency
        hashtag_counts = Counter(hashtags)
        top_hashtags = hashtag_counts.most_common(20)
        
        print("\nTop 20 Hashtags:")
        for tag, count in top_hashtags:
            print(f"#{tag}: {count}")
        
        # Plot top hashtags
        plt.figure(figsize=(12, 6))
        pd.DataFrame(top_hashtags, columns=['hashtag', 'count']).plot.bar(x='hashtag', y='count')
        plt.title('Top 20 Hashtags')
        plt.ylabel('Frequency')
        plt.xticks(rotation=45)
        plt.show()
    
    def user_analysis(self):
        """Analyze user behavior (for Twitter)"""
        if self.data is None or 'user.screen_name' not in self.data.columns:
            print("No user data available for analysis.")
            return
        
        print("\nUser Analysis:")
        
        # Most active users
        active_users = self.data['user.screen_name'].value_counts().head(10)
        print("\nTop 10 Most Active Users:")
        print(active_users)
        
        # Plot active users
        plt.figure(figsize=(12, 6))
        active_users.plot(kind='bar')
        plt.title('Top 10 Most Active Users')
        plt.ylabel('Number of Posts')
        plt.xticks(rotation=45)
        plt.show()
        
        # Most influential users (by retweets)
        if 'retweet_count' in self.data.columns:
            influential_users = self.data.groupby('user.screen_name')['retweet_count'].sum().nlargest(10)
            print("\nTop 10 Most Influential Users (by retweets):")
            print(influential_users)
            
            plt.figure(figsize=(12, 6))
            influential_users.plot(kind='bar')
            plt.title('Top 10 Most Influential Users (by retweets)')
            plt.ylabel('Total Retweets')
            plt.xticks(rotation=45)
            plt.show()
    
    def network_analysis(self):
        """Perform network analysis (for Twitter mentions)"""
        if self.data is None or 'entities.user_mentions' not in self.data.columns:
            print("No mention data available for network analysis.")
            return
        
        print("\nNetwork Analysis:")
        
        # Create a directed graph
        G = nx.DiGraph()
        
        # Add edges based on mentions
        for _, row in self.data.iterrows():
            if isinstance(row['entities.user_mentions'], list) and row['user.screen_name']:
                source = row['user.screen_name']
                for mention in row['entities.user_mentions']:
                    if isinstance(mention, dict) and 'screen_name' in mention:
                        target = mention['screen_name']
                        if G.has_edge(source, target):
                            G[source][target]['weight'] += 1
                        else:
                            G.add_edge(source, target, weight=1)
        
        if not G.edges():
            print("No mention relationships found.")
            return
        
        # Basic network stats
        print(f"Number of nodes: {G.number_of_nodes()}")
        print(f"Number of edges: {G.number_of_edges()}")
        
        # Calculate degree centrality
        degree_centrality = nx.degree_centrality(G)
        top_users = sorted(degree_centrality.items(), key=lambda x: x[1], reverse=True)[:10]
        
        print("\nTop 10 Users by Degree Centrality:")
        for user, centrality in top_users:
            print(f"{user}: {centrality:.4f}")
        
        # Visualize the network
        plt.figure(figsize=(12, 12))
        pos = nx.spring_layout(G, k=0.3)
        nx.draw_networkx_nodes(G, pos, node_size=50)
        nx.draw_networkx_edges(G, pos, alpha=0.2)
        nx.draw_networkx_labels(G, pos, font_size=8)
        plt.title('User Mention Network')
        plt.axis('off')
        plt.show()
    
    def run_analysis(self):
        """Run complete analysis workflow"""
        if self.data is None:
            print("No data loaded. Please load data first.")
            return
        
        self.preprocess_data()
        self.detect_platform()
        
        while True:
            print("\nAnalysis Options:")
            print("1. Basic Statistics")
            print("2. Sentiment Analysis")
            print("3. Engagement Analysis")
            print("4. Temporal Analysis")
            print("5. Text Analysis")
            print("6. Hashtag Analysis (Twitter)")
            print("7. User Analysis (Twitter)")
            print("8. Network Analysis (Twitter)")
            print("9. Run All Analyses")
            print("0. Return to Main Menu")
            
            choice = input("Select an option (0-9): ")
            
            if choice == '1':
                self.basic_stats()
            elif choice == '2':
                self.sentiment_analysis()
            elif choice == '3':
                self.engagement_analysis()
            elif choice == '4':
                self.temporal_analysis()
            elif choice == '5':
                self.text_analysis()
            elif choice == '6':
                self.hashtag_analysis()
            elif choice == '7':
                self.user_analysis()
            elif choice == '8':
                self.network_analysis()
            elif choice == '9':
                self.basic_stats()
                self.sentiment_analysis()
                self.engagement_analysis()
                self.temporal_analysis()
                self.text_analysis()
                if self.platform == 'Twitter':
                    self.hashtag_analysis()
                    self.user_analysis()
                    self.network_analysis()
            elif choice == '0':
                break
            else:
                print("Invalid choice. Please try again.")
            
            input("\nPress Enter to continue...")

def main():
    print("""
    **************************************
    *   SOCIAL MEDIA ANALYTICS TOOL      *
    **************************************
    """)
    
    analyzer = SocialMediaAnalytics()
    
    while True:
        print("\nMain Menu:")
        print("1. Load Data")
        print("2. Run Analysis")
        print("3. Exit")
        
        choice = input("Select an option (1-3): ")
        
        if choice == '1':
            file_path = input("Enter path to data file (JSON or CSV): ")
            if os.path.exists(file_path):
                if analyzer.load_data(file_path):
                    print("Data loaded successfully.")
            else:
                print("File not found. Please try again.")
        elif choice == '2':
            analyzer.run_analysis()
        elif choice == '3':
            print("Exiting program...")
            break
        else:
            print("Invalid choice. Please try again.")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()