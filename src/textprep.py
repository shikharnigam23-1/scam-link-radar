# Text cleaning shared by notebook 02 and the dashboard, so both always clean text the same way.
import re
from urllib.parse import urlparse

from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import TreebankWordTokenizer

# English stopwords + web junk words + Blogger template words (same list as notebook 02)
STOP_WORDS = set(stopwords.words("english")) | {"com", "www", "http", "https", "html",
                                               "blogger", "blog", "powered", "blogspot"}
_lemmatizer = WordNetLemmatizer()
_tokenizer = TreebankWordTokenizer()   # the word splitter inside nltk.word_tokenize, no download needed


def clean(text):
    """Lower-case, drop links and non-letters, remove stopwords and tiny words, lemmatise. Returns a list of words."""
    text = str(text).lower()
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)     # remove links
    text = re.sub(r"[^a-z\s]", " ", text)                   # keep letters only
    tokens = _tokenizer.tokenize(text)                      # same words as nltk.word_tokenize
    return [_lemmatizer.lemmatize(t) for t in tokens
            if t not in STOP_WORDS and len(t) > 2]


def url_text(u):
    """The part of a web address the URL model reads: domain + path, lower-case."""
    p = urlparse(str(u).lower())
    return p.netloc + p.path
