"""Lexical entries keyed by tree forms, with underscores for spaces."""

# Attitude predicates and DDR domains (H&L §3.2.4, C&P (53)).
AttPredKG = {
    # Mandarin
    "renwei": {"gloss": "think"}, "zhidao": {"gloss": "know"}, "juede": {"gloss": "feel"},
    "danxin": {"gloss": "worry"}, "shuo": {"gloss": "say", "kind": "speech"},
    "gaosu": {"gloss": "tell", "kind": "speech"}, "yiwei": {"gloss": "think"},
    "xiangxin": {"gloss": "believe"},
    "biaoshi": {"gloss": "indicate", "kind": "source"},   # subject may be an information source (H&L fn. 18)
    # Vietnamese
    "nghĩ": {"gloss": "think"}, "tin": {"gloss": "believe"}, "tưởng": {"gloss": "assume"},
    "biết": {"gloss": "know"}, "bảo": {"gloss": "tell", "kind": "speech"},
    "nói": {"gloss": "say", "kind": "speech"}, "kể": {"gloss": "tell", "kind": "speech"},
    "thuyết_phục": {"gloss": "convince", "kind": "speech"}, "nghe_nói": {"gloss": "hear"}, "nghe": {"gloss": "hear"},
    "chứng_tỏ": {"gloss": "prove", "kind": "source"},
    # Japanese
    "omow": {"gloss": "think"}, "iw": {"gloss": "say", "kind": "speech"},
    "tutae": {"gloss": "tell", "kind": "speech"},
    # Tamil
    "so-nn": {"gloss": "say", "kind": "speech"}, "namb": {"gloss": "believe"},
    "nene": {"gloss": "think"}, "teri": {"gloss": "know"},
}

# Sensory perspective (C&P §3.2).
PerceptKG = {"thấy": {"gloss": "see"}}

# Experiencer objects (H&L (41a), C&P fn. 11).
PsychObjKG = {
    "xia-le": {"gloss": "scare"}, "làm": {"gloss": "make"}, "shǐ": {"gloss": "make"},
    "utyooten-ni_si-ta": {"gloss": "make.ecstatic"},
}

# Other verbs (glosses for semantics.py; 'directed' for Lyu & Kaiser 2021).
VerbKG = {
    "hen": {"gloss": "hate"}, "shi": {"gloss": "be"}, "piping": {"gloss": "criticize", "directed": "other"},
    "piping-le": {"gloss": "criticize", "directed": "other"}, "xihuan": {"gloss": "like"},
    "hai-le": {"gloss": "hurt"}, "song": {"gloss": "give"}, "qipian": {"gloss": "cheat"},
    "kuajiang": {"gloss": "praise"}, "kuajiang-le": {"gloss": "praise"}, "zancheng": {"gloss": "agree"},
    "bầu": {"gloss": "vote.for", "directed": "other"}, "hại": {"gloss": "hurt"},
    "trách": {"gloss": "criticize", "directed": "other"}, "thích": {"gloss": "like"},
    "phê_bình": {"gloss": "criticize"}, "yêu": {"gloss": "love"}, "đặt": {"gloss": "put"},
    "gặp": {"gloss": "meet"}, "cứu": {"gloss": "save"}, "quay": {"gloss": "spin"},
    "rút": {"gloss": "withdraw"}, "trộm": {"gloss": "steal"}, "thăm": {"gloss": "visit"},
    "hài_lòng": {"gloss": "be.satisfied"},
    "home": {"gloss": "praise"}, "erab": {"gloss": "elect"}, "kake": {"gloss": "pour.on"},
    "in'yoo": {"gloss": "quote"}, "kasi": {"gloss": "lend"}, "mukae": {"gloss": "pick.up"},
    "suisen": {"gloss": "recommend"}, "paar": {"gloss": "see"}, "tookkapoo": {"gloss": "lose"},
    "poo": {"gloss": "go"}, "ʤej": {"gloss": "win"},
}

# Source nouns (H&L (79), fn. 18).
NounKG = {
    "baogao": {"source": True}, "xin": {"source": True}, "bức_thư": {"source": True},
    "biaoqing": {"source": True}, "shibai": {"source": False}, "jiaoao": {"source": False},
}

# Adjunct connectives (written as [C x] inside the adjunct CP).
ConnKG = {
    "yinwei": "cause", "vì": "cause", "node": "cause",
    "shihou": "time", "dang": "time", "khi": "time", "toki": "time",
}

# Register conflicts for pronominal mình (C&P §4.5.1).
SpeakerClashes = {"mình": frozenset({"tao", "tôi"})}

ReflexiveKG = {
    "ziji":  {"lang": "zh", "profiles": ["HL2001", "COLE2006"]},
    "mình":  {"lang": "vi", "profiles": ["CP2026"], "speaker_pronoun": True},   # C&P §4.5, (81)
    "zibun": {"lang": "ja", "profiles": ["N2014"]},
    "taan":  {"lang": "ta", "profiles": ["S2018"]},
}

# Kuno & Kaburaki (1977), Kuno (1987), cited in C&P (48).
SAP_EH = {1: 3, 2: 2, 3: 1}        # Speaker > Hearer > 3rd person  (C&P (48))
