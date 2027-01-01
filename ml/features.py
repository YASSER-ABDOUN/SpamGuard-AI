import re
import unicodedata
from functools import partial
import numpy as np
from nltk.stem import PorterStemmer, WordNetLemmatizer
from scipy.sparse import csr_matrix
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer, ENGLISH_STOP_WORDS
from sklearn.pipeline import FeatureUnion
from sklearn.preprocessing import FunctionTransformer

URL = re.compile(r"(?:https?://|www\.)\S+", re.I)
EMAIL = re.compile(r"[\w.+-]+@[\w.-]+\.\w+")
PHONE = re.compile(r"(?<!\w)\+?\d(?:[ ()-]?\d){6,14}(?!\w)")
TOKEN = re.compile(r"\w+|[^\w\s]")
CURRENCY = re.compile(r"[$£€¥₹]")
STEM = PorterStemmer()
LEMMA = WordNetLemmatizer()
NAMES = ["length", "words", "digits", "urls", "uppercase", "exclamations", "currency", "special"]


def normalize(text, mask=True, stop=False, morph=None):
    value = unicodedata.normalize("NFKC", text).lower()
    if mask:
        for pattern, tag in [
            (URL, "urltoken"),
            (EMAIL, "emailtoken"),
            (PHONE, "phonetoken"),
            (CURRENCY, "moneytoken"),
        ]:
            value = pattern.sub(f" {tag} ", value)
    tokens = TOKEN.findall(value)
    if stop:
        tokens = [t for t in tokens if t not in ENGLISH_STOP_WORDS]
    if morph == "stem":
        tokens = [STEM.stem(t) for t in tokens]
    elif morph == "lemma":
        tokens = [LEMMA.lemmatize(t) for t in tokens]
    return " ".join(tokens)


def indicators(text):
    n = max(len(text), 1)
    return [
        len(text),
        len(text.split()),
        sum(c.isdigit() for c in text),
        len(URL.findall(text)),
        sum(c.isupper() for c in text) / n,
        text.count("!"),
        len(CURRENCY.findall(text)),
        sum(not c.isalnum() and not c.isspace() for c in text) / n,
    ]


def numerical(texts):
    return csr_matrix(np.log1p([indicators(t) for t in texts]) / 4)


def names(transformer, features):
    return np.asarray(NAMES, dtype=object)


def features(kind="word", mask=True, extra=False, stop=False, morph=None):
    encoder = CountVectorizer if kind == "bow" else TfidfVectorizer
    prep = partial(normalize, mask=mask, stop=stop, morph=morph)
    branches = [
        (
            "word",
            encoder(
                preprocessor=prep,
                token_pattern=r"(?u)\w+|[^\w\s]",
                ngram_range=(1, 2),
                min_df=2,
                max_features=14000,
            ),
        )
    ]
    if kind == "hybrid":
        branches.append(
            (
                "char",
                TfidfVectorizer(
                    preprocessor=prep,
                    analyzer="char_wb",
                    ngram_range=(3, 5),
                    min_df=3,
                    max_features=22000,
                    sublinear_tf=True,
                ),
            )
        )
    if extra:
        branches.append(("numeric", FunctionTransformer(numerical, feature_names_out=names)))
    return FeatureUnion(branches)
