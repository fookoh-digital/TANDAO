# app/services/twitter.py
import tweepy
from flask import current_app
from functools import wraps
from time import sleep
from app.utils.errors import RateLimitExceeded

class TwitterService:
    def __init__(self):
        self.api = self._authenticate()

    def _authenticate(self):
        auth = tweepy.OAuthHandler(
            current_app.config['TWITTER_API_KEY'],
            current_app.config['TWITTER_API_SECRET']
        )
        return tweepy.API(auth, wait_on_rate_limit=True)

    def handle_rate_limit(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            try:
                return f(*args, **kwargs)
            except tweepy.RateLimitError:
                current_app.logger.warning("Twitter API rate limit exceeded")
                raise RateLimitExceeded("Twitter API rate limit exceeded")
            except tweepy.TweepError as e:
                current_app.logger.error(f"Twitter API error: {str(e)}")
                raise
        return wrapper

    @handle_rate_limit
    def get_user_timeline(self, handle, count=200):
        tweets = []
        for tweet in tweepy.Cursor(
            self.api.user_timeline,
            screen_name=handle,
            tweet_mode="extended",
            count=min(count, 200)
        ).items(count):
            tweets.append({
                'id': tweet.id,
                'created_at': tweet.created_at,
                'text': tweet.full_text,
                'retweet_count': tweet.retweet_count,
                'favorite_count': tweet.favorite_count,
                'hashtags': [h['text'] for h in tweet.entities['hashtags']],
                'mentions': [m['screen_name'] for m in tweet.entities['user_mentions']],
                'url': f"https://twitter.com/{handle}/status/{tweet.id}"
            })
        return tweets