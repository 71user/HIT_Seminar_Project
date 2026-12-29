"""Independent implementation based on Appendix D.1, not the historical file."""
import re
from unicodedata import normalize
from statistics import mean

def clean(text):
    s=normalize("NFKC",str(text))
    s=re.sub(r'[\u0591-\u05bd\u05bf\u05c1\u05c2\u05c4\u05c5\u05c7\u200b-\u200f\u202a-\u202e\ufeff]', '', s)
    s=re.sub(r'https?://\S+|www\.\S+|\S+@\S+\.\S+', ' ',s,flags=re.I)
    s=re.sub(r'\(\s*(?:צילום|קרדיט|photo credit|photo)\s*[:：][^()]*\)',' ',s,flags=re.I)
    s=re.sub(r'#(?=\w*\d)(?=\w*[A-Za-z])\w+', ' ',s)
    return ' '.join(s.split())

def words(s):
    return re.findall(r"""[א-ת]+(?:['"׳״’][א-ת]+)*""",s)

heb_words=words

def mean_hebrew_letters(s):
    return mean(len(re.findall('[א-ת]',w)) for w in words(s))

def mean_segment_words(s):
    sizes=[len(words(t)) for t in re.split(r'[!?…]+|(?<!\d)\.|\.(?!\d)',s)]
    return mean(x for x in sizes if x)

def eligible(s):
    return bool(words(s)) and all('א'<=x<='ת' for x in s if x.isalpha())
