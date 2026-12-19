# Text cleaning shared by notebook 02 and the dashboard, so both always clean text the same way.
import re
from pathlib import Path
from urllib.parse import urlparse

import nltk

# NLTK word lists: use the copy bundled with the dashboard (app/snapshot/nltk_data) when it is there,
# so Streamlit Cloud needs nothing extra. On the Mac and in Colab the usual NLTK folders are used.
_BUNDLED = Path(__file__).resolve().parent.parent / "app" / "snapshot" / "nltk_data"
if _BUNDLED.exists() and str(_BUNDLED) not in nltk.data.path:
    nltk.data.path.insert(0, str(_BUNDLED))


def _ensure(resource, package):
    """Make sure an NLTK resource is available; download it once only if it is missing everywhere."""
    try:
        nltk.data.find(resource)
        return True
    except LookupError:
        try:
            return nltk.download(package, quiet=True)
        except Exception:
            return False


from nltk.corpus import stopwords  # noqa: E402
from nltk.stem import WordNetLemmatizer  # noqa: E402
from nltk.tokenize import TreebankWordTokenizer  # noqa: E402

# English stopwords + web junk words + Blogger template words (same list as notebook 02)
_JUNK = {"com", "www", "http", "https", "html", "blogger", "blog", "powered", "blogspot"}
if _ensure("corpora/stopwords", "stopwords"):
    STOP_WORDS = set(stopwords.words("english")) | _JUNK
else:  # last resort so the app still starts: scikit-learn's English list (slightly different words)
    from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
    STOP_WORDS = set(ENGLISH_STOP_WORDS) | _JUNK

_HAS_WORDNET = _ensure("corpora/wordnet", "wordnet")
_lemmatizer = WordNetLemmatizer()
_tokenizer = TreebankWordTokenizer()   # the word splitter inside nltk.word_tokenize, no download needed


def _lemma(t):
    return _lemmatizer.lemmatize(t) if _HAS_WORDNET else t


def clean(text):
    """Lower-case, drop links and non-letters, remove stopwords and tiny words, lemmatise. Returns a list of words."""
    text = str(text).lower()
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)     # remove links
    text = re.sub(r"[^a-z\s]", " ", text)                   # keep letters only
    tokens = _tokenizer.tokenize(text)                      # same words as nltk.word_tokenize
    return [_lemma(t) for t in tokens
            if t not in STOP_WORDS and len(t) > 2]


def url_text(u):
    """The part of a web address the URL model reads: domain + path, lower-case."""
    p = urlparse(str(u).lower())
    return p.netloc + p.path
