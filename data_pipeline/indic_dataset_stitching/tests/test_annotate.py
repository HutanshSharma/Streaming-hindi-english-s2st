import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import annotate as A

def kinds(t, **k):
    return [(s["kind"], s["text"]) for s in A.annotate(t, **k) if s["kind"] != "plain"]

def test_repeat(): assert kinds("हाँ हाँ ठीक है") == [("repeat", "हाँ हाँ")]
def test_triple_repeat(): assert kinds("मैं मैं मैं जाऊँगा") == [("repeat", "मैं मैं मैं")]
def test_natural_double_is_not_disfluency(): assert kinds("धीरे धीरे चलो और कभी कभी रुको") == []
def test_false_start(): assert kinds("पेटीएम पर खरीद खरीदारी की") == [("stutter", "खरीद खरीदारी")]
def test_common_word_prefix_ignored(): assert kinds("काम कर करके थक गया") == []
def test_filler(): assert kinds("मैं अं कल आऊँगा") == [("filler", "अं")]
def test_a_is_filler_in_hindi_only():
    assert kinds("मैं अ कल") == [("filler", "अ")]
    assert kinds("इट इज़ अ फेस्टिवल", hiacc=True) == []
def test_exclamation(): assert kinds("अरे वाह क्या बात है") == [("exclamation", "अरे"), ("exclamation", "वाह")]
def test_exclamation_mark(): assert kinds("बहुत बढ़िया! चलो") == [("exclamation", "बढ़िया!")]
def test_nukta_forms(): assert kinds("उफ़ कितनी गर्मी") == [("exclamation", "उफ़")]
def test_punctuation_stripped(): assert kinds("हाँ, हाँ। ठीक") == [("repeat", "हाँ, हाँ।")]
def test_text_preserved_exactly():
    t = "मैं मैं अं कल अरे आऊँगा धीरे धीरे"
    assert " ".join(s["text"] for s in A.annotate(t)) == t
def test_internal_pauses():
    p = A.internal_pauses([[0, 16000], [24000, 30000], [31000, 40000]], 40000, 16000, 2.0)
    assert p == [dict(at_s=3.0, length_s=0.5)]
def test_number_repeats_are_not_disfluency():
    assert kinds("खाता शून्य शून्य शून्य सात सात नौ") == []
def test_grammatical_doubles_are_not_disfluency():
    assert kinds("काम करते करते कितने कितने लोग") == []
def test_number_text_preserved():
    t = "नंबर शून्य शून्य है"
    assert " ".join(s["text"] for s in A.annotate(t)) == t
