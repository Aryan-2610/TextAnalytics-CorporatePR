import spacy
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from modules.metrics_engine import calculate_linguistic_metrics

try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    import os
    os.system("python -m spacy download en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

sentiment_analyzer = SentimentIntensityAnalyzer()

def get_entity_sentiment(text, target_brand):
    """
    Uses spaCy NER sentence segmentation to isolate sentences containing 
    the target brand, calculating exact targeted sentiment values.
    """
    doc = nlp(text)
    
    target_sentences = [
        sent.text for sent in doc.sents 
        if target_brand.lower() in sent.text.lower()
    ]
    
    if not target_sentences:
        return sentiment_analyzer.polarity_scores(text)['compound']
        
    scores = [sentiment_analyzer.polarity_scores(s)['compound'] for s in target_sentences]
    
    return sum(scores) / len(scores)

def analyze_press_release(text):
    """
    Executes a complete corporate communication audit by passing text 
    through both the manual metrics layer and the VADER engine.
    """
    readability = calculate_linguistic_metrics(text)
    sentiment = sentiment_analyzer.polarity_scores(text)
    
    return {
        "readability": readability,
        "sentiment": sentiment
    }