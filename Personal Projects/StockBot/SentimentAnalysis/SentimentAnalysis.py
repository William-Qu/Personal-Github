import feedparser
import requests
from bs4 import BeautifulSoup
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from urllib.parse import quote
from googlenewsdecoder import gnewsdecoder, GoogleDecoder
import trafilatura
from transformers import AutoTokenizer, AutoModel, AutoModelForSequenceClassification
import torch
import re
import torch.nn.functional as F

from MachineLearningTrader import configML



# model_name = "yiyanghkust/finbert-tone"

# config = BertConfig.from_pretrained(model_name)
#
# finbert_tokenizer = BertTokenizer.from_pretrained(model_name)
#
# finbert_model = BertForSequenceClassification.from_pretrained(
#    model_name,
#    config=config
# )

model_name = '9mark9/finbert-deberta-large-sentiment'

# finbert_model = AutoModelForSequenceClassification.from_pretrained(model_name)
# finbert_tokenizer = AutoTokenizer.from_pretrained(model_name)

finbert_tokenizer = AutoTokenizer.from_pretrained('sentence-transformers/all-roberta-large-v1')
finbert_model = AutoModel.from_pretrained('sentence-transformers/all-roberta-large-v1')

labels = ['Positive', 'Negative', 'Neutral']

def mean_pooling(model_output, attention_mask):
    token_embeddings = model_output[0] #First element of model_output contains all token embeddings
    input_mask_expanded = attention_mask.unsqueeze(-1).expand(token_embeddings.size()).float()
    return torch.sum(token_embeddings * input_mask_expanded, 1) / torch.clamp(input_mask_expanded.sum(1), min=1e-9)



def fetch_news(session, query, num_articles=10):

    search_url = f"https://news.google.com/rss/search?q={quote(query)}"

    feed = feedparser.parse(search_url)
    news_items = feed.entries[:num_articles]

    articles = []

    decoder = GoogleDecoder()

    decoder.client.cookies.set(
        "CONSENT", "YES+cb", domain=".google.com"
    )

    decoder.client.cookies.set(
        "SOCS", "CAI", domain=".google.com"
    )

    for item in news_items:

        title = item.get("title", "")
        link = item.get("link", "")
        published = item.get("published", "")

        publisher_url = resolve_article_url(link, decoder)

        content = (
            fetch_article_content(session, publisher_url)
            if publisher_url else None
        )

        source = item.get("source", {})

        if content:
            articles.append({
                "title": title,
                "link": link,
                "publisher_url": publisher_url,
                "publisher": source.get("title"),
                "published": published,
                "content": content
            })

    return articles

def resolve_article_url(link, decoder):
    try:
        result = decoder.decode_google_news_url(link)

        #print("Decoder result:", result)

        if isinstance(result, str) and result.startswith("http"):
            return result

        if isinstance(result, dict):
            if result.get("success"):
                return result.get("decoded_url")

            if result.get("status"):
                return result.get("decoded_url")

        return None

    except Exception as e:
        print("Decoder error:", e)
        return None

def fetch_article_content(session, url):
    try:
        response = session.get(url, timeout=10, allow_redirects=True)

        response.raise_for_status()
        content_type = response.headers.get("Content-Type", "")

        if "text/html" not in content_type:
            return None

        soup = BeautifulSoup(response.text, "html.parser")
        paragraphs = soup.find_all("p")
        content = " ".join(
            p.get_text(" ", strip=True)
            for p in paragraphs
        )

        return content if content else None

    except requests.RequestException as e:
        print(f"Could not retrieve {url}: {e}")
        return None


def analyze_sentiment(text):
    analyzer = SentimentIntensityAnalyzer()
    scores = analyzer.polarity_scores(text)
    polarity = scores['compound']

    # analysis = TextBlob(text)
    # polarity = analysis.sentiment.polarity

    if polarity > 0.03:
        sentiment = 'Positive'
    elif polarity < -0.03:
        sentiment = 'Negative'
    else:
        sentiment = 'Neutral'

    print(f'\nPolarity: {polarity}')
    print(f'Sentiment: {sentiment}')
    print(f'Text: {text}')

    return polarity, sentiment


# def analyze_sentiment(text):
#     if not text.strip():
#         return 0.0, 'Neutral'

#     inputs = finbert_tokenizer(text, return_tensors="pt", truncation=True, max_length=512)
#     with torch.no_grad():
#         outputs = finbert_model(**inputs)

#     logits = outputs.logits
#     probabilities = torch.softmax(logits, dim=1).numpy()[0]
#     max_index = np.argmax(probabilities)
#     sentiment = labels[max_index]
#     confidence = probabilities[max_index]

#     return confidence, sentiment

def summarize_sentiments(articles):
    summary = {
        "Positive": 0,
        "Negative": 0,
        "Neutral": 0
    }

    for article in articles:
        # print("-"*25)
        # print(f"\n--- Analyzing Article: {article['title']} ---")
        # print(f"Published: {article['published']}")
        # print(article['content'])
        #_, sentiment = analyze_sentiment(article['title'] + " # " + article['content'])
        polarity_title, _ = analyze_sentiment(article['title'])
        polarity_content, _ = analyze_sentiment(article['content'])

        polarity = (polarity_title + polarity_content) / 2

        if polarity > 0.05:
            sentiment = 'Positive'
        elif polarity < -0.05:
            sentiment = 'Negative'
        else:
            sentiment = 'Neutral'

        summary[sentiment] += 1

    total = len(articles)
    print("\n--- Market Sentiment Summary ---")
    print(f"Total articles analyzed: {total}")


    purchase_percent = 0.5
    for sentiment, count in summary.items():
        percent = (count / total) * 100
        print(f"{sentiment}: {count} ({percent:.2f}%)")

        if sentiment == 'Positive':
            purchase_percent += 0.5 * (count / total)
        elif sentiment == 'Negative':
            purchase_percent -= 0.5 * (count / total) * 2 # Since the bot is very "optimistic" I am trying to double its negativity
    
    print(f"The recommendation percent of purchase is: {purchase_percent * 100: .2f}")


def main():
    # Potentially seperate sentiment analysis into three categories:
        # 1) Macroeconomic sentiment: Federal Reserve, Inflation, Interest Rates, US Economy, Unemployment.
        # 2) Market sentiment: Stock Market, Market Crash, Investor Sentiment.
        # 3) Risk sentiment: Geopolitical Risk, Corporate Earnings.
    queries = [
    "Stock Market",
    "Federal Reserve",
    "Inflation",
    "Interest Rates",
    "US Economy",
    "Market Crash",
    "Corporate Earnings",
    "Geopolitical Risk",
    "Unemployment",
    "Investor Sentiment"
    ]


    session = requests.Session()

    session.headers.update({
        "User-Agent": "MyNewsResearchBot/1.0 (contact: your-email@example.com)",
        "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "en-US,en;q=0.9",
    })

    num_articles_per_query = 2
    all_articles = []


    for query in queries:
        print(f"Fetching news articles for '{query}'...\n")
        articles = fetch_news(session, query, num_articles_per_query)
        all_articles.extend(articles)

    # for idx, article in enumerate(all_articles, 1):
    #     print(f"Article {idx}: {article['title']}")
    #     print(f"Link: {article['link']}")
    #     print(f"Published: {article['published']}")
    #
    #     polarity, sentiment = analyze_sentiment(str(article['title']) + ' # ' + str(article['content']))  # or article['title']
    #     print(f"Sentiment: {sentiment} (Polarity: {polarity:.2f})\n")

    # Tokenize sentences
    for article in articles:
        encoded_input = finbert_tokenizer(article['content'], padding=True, truncation=True, return_tensors='pt')

        # Compute token embeddings
        with torch.no_grad():
            model_output = finbert_model(**encoded_input)

        # Perform pooling
        sentence_embeddings = mean_pooling(model_output, encoded_input['attention_mask'])

        # Normalize embeddings
        sentence_embeddings = F.normalize(sentence_embeddings, p=2, dim=1)

        print("Sentence embeddings:")
        print(sentence_embeddings)
        #summarize_sentiments(all_articles)

        # The 9mark9/finbert-deberta-large-sentiment model on all articles
        # --- Market SentimentSummary ---
        # Total articles analyzed: 53
        # Positive: 37(69.81 %)
        # Negative: 16(30.19 %)
        # Neutral: 0(0.00 %)
        # The
        # recommendation
        # percent
        # of
        # purchase is: 54.72

if __name__ == "__main__":
    main()
