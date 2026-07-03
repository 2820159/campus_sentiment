from datetime import datetime
from models import db


class Post(db.Model):
    __tablename__ = 'posts'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(512), nullable=False)
    content = db.Column(db.Text, nullable=False)
    source = db.Column(db.String(64), default='未知来源', nullable=False)
    url = db.Column(db.String(1024))
    author = db.Column(db.String(128))
    publish_time = db.Column(db.DateTime, nullable=False)
    likes = db.Column(db.Integer, default=0, nullable=False)
    comments = db.Column(db.Integer, default=0, nullable=False)
    shares = db.Column(db.Integer, default=0, nullable=False)
    sentiment = db.Column(db.Enum('positive', 'negative', 'neutral'), default='neutral', nullable=False)
    sentiment_score = db.Column(db.Float, default=0.0, nullable=False)
    topic = db.Column(db.String(64))
    keywords = db.Column(db.String(512))
    status = db.Column(db.Enum('normal', 'warning', 'danger'), default='normal', nullable=False)
    is_processed = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content[:200] + '...' if len(self.content) > 200 else self.content,
            'source': self.source,
            'author': self.author,
            'publish_time': self.publish_time.strftime('%Y-%m-%d %H:%M') if self.publish_time else '',
            'likes': self.likes,
            'comments': self.comments,
            'shares': self.shares,
            'sentiment': self.sentiment,
            'sentiment_score': self.sentiment_score,
            'topic': self.topic,
            'keywords': self.keywords,
            'status': self.status,
        }

    def __repr__(self):
        return f'<Post {self.id}: {self.title[:30]}>'
