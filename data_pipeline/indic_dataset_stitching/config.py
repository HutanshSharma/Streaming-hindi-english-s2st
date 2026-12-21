"""Every constant that affects the output lives here, so a dataset is fully described by this file and its plan."""
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
ARCHIVE = os.path.join(ROOT, "archive")
WORK = os.path.join(ROOT, "work")
CHUNKS = os.path.join(WORK, "chunks")
# Local copies of the source corpora (see README.md):
#   ENGINE_IV_MOUNT   folder with the IndicVoices Hindi train-*.parquet shards (audio included)
#   ENGINE_IV_META    folder with parquet files carrying the metadata columns; defaults to ENGINE_IV_MOUNT, since the
#                     full shards hold the same columns
#   ENGINE_HIACC_ZIP  the HiACC corpus zip
IV_MOUNT = os.environ.get("ENGINE_IV_MOUNT")
IV_META = os.environ.get("ENGINE_IV_META") or IV_MOUNT
HIACC_ZIP = os.environ.get("ENGINE_HIACC_ZIP")
HIACC_META = os.path.join(ARCHIVE, "hiacc_meta")  # written by prepare_inputs.py from the HiACC zip
LEXICON = os.path.join(ROOT, "hiacc_translit_lexicon.json")

# Where everything goes inside the final folder.
OUT = dict(index="clips_index.csv", metadata="metadata/clip_metadata.jsonl", transcripts="transcripts", hi_text="hi_text", hi_text_all="hi_text/hi_text.jsonl",
           qa="qa/clip_qa.jsonl", rejected="qa/rejected_chunks.jsonl", stats="qa/build_stats.json", report="qa/QC_REPORT.md", listen="qa/listen_100.html", sheet="qa/listening_sheet.csv")


def out_path(root, key):
    return os.path.join(root, *OUT[key].split("/"))


SEED = 20261104
TSR = 24000

IV_CORPUS = "IndicVoices hindi (ai4bharat/IndicVoices, CC BY 4.0, revision c96f9088f138cf89d419da7e8e643e1f05c00a87)"
HIACC_CORPUS = "HiACC adult (Hinglish Adult and Children Code-switched Corpus, CC BY 4.0)"

# ENGINE_TEST=1 runs everything on audio that is already downloaded, at a small scale, to prove the code before the long run.
TEST = os.environ.get("ENGINE_TEST") == "1"
BATCH = "test_cached" if TEST else "full_115"  # folder name only; the target is TARGET_SOURCE_H below

# Hours are counted the way the problem statement counts them: the union of source-file intervals, not WAV length.
TARGET_SOURCE_H = 1.0 if TEST else 100.0  # quality was put ahead of hours, so the first target of 115 h became about 100 h
_SCALE = 1.0 / 115.0 if TEST else 1.0  # category quotas stay as they are; "general" is what shrinks when the target falls
# Scarce categories take everything that passes, up to the quota. "general" is filled last to reach the target, so any
# shortfall elsewhere is made up automatically.
QUOTA_H = {k: v * _SCALE for k, v in {"scripts": 19.0, "roleplay": 14.0, "review": 11.0, "domain": 24.0, "hiacc": 3.0,
                                       "unintelligible": 0.3, "no_speech": 0.7, "phone": 21.0}.items()}
FETCH_H = {k: v * _SCALE for k, v in {"phone": 60.0, "general": 50.0}.items()}  # abundant categories, with spare hours for the gates
RANK_MIN_S = 60.0  # runs shorter than one full clip are ranked as if this long, so short runs do not rise on density alone
SPEAKER_CAP_S = {"phone": 300, "general": 300}  # keeps a few talkative speakers from dominating

# Metadata gates
BAD_FLAGS = ["chatter_persistent", "echo_present", "low_volume", "unclear_audio", "wrong_language", "off_topic",
             "skipping_words", "long_pauses", "mispronunciation", "noise_persistent", "chatter_intermittent"]
MIN_CHUNK_S = 0.3
WPS_RANGE = (0.5, 7.0)  # words per second of chunk, to catch transcript and audio that cannot belong together
MIN_UNINTELLIGIBLE_S = 1.0

# Categories
SCRIPTS = ["Digital Payment Commands", "Umang Commands", "Bigbasket Commands", "Aadhaar", "PAN", "Passport Seva", "EPFO",
           "Digilocker", "Gas Booking", "Electricity Bill Payments", "Electronic Shopping", "Cloth Shopping"]
ROLEPLAY = ["Ola/Uber Prompts", "Swiggy Prompts"]
DOMAIN = ["DOI - Banking And Insurance", "DOI - Business", "DOI - Legal", "DOI - Government"]

# Clip shaping
MAX_CLIP_S = 60.0
MIN_CLIP_S = {"scripts": 6.0, "hiacc": 6.0, "roleplay": 10.0, "review": 10.0, "domain": 10.0, "phone": 10.0, "general": 10.0, "unintelligible": 1.0, "no_speech": 3.0}
TARGET_RANGE_S = (50.0, 59.0)  # seeded per clip. Aimed high because splits at joins already supply plenty of shorter clips, and Sarvam recommends training audio up to 60 s
PAUSE_RANGE_S = (0.150, 0.400)
FADE_RANGE_S = (0.005, 0.010)
MAX_EDGE_SILENCE_S = 0.30  # at a join only; the start and end of a clip keep their natural silence, as Sarvam advised
MIN_HINDI_WORD_SHARE = 0.25  # a clip must still be Hindi-led, not English only
NO_SPEECH_MIN_STRETCH_S = 1.5
NO_SPEECH_MARGIN_S = 0.15

# Chunk and join gates
GATE = dict(
    max_clipped_share=0.005,
    min_speech_dbfs=-35.0,
    min_snr_db=15.0,
    min_vad_ratio=0.30,
    wps_speech_range=(0.6, 9.0),
    dur_tolerance_s=0.05,
    edge_hot=0.5,  # energy 10 to 30 ms from a chunk edge, relative to the chunk's RMS
    max_level_jump_db=10.0,  # speech level difference across a join
    max_floor_jump_db=15.0,  # background noise difference across a join, which would sound like a change of room
    narrow_hf=1e-4,  # share of energy above 4.2 kHz below which audio counts as telephone bandwidth
    wide_hf=1e-3,
    speaker_min_sim=0.60,  # placed from the different-speaker and same-speaker scores in gate_summary.json
    speaker_min_s=1.5,  # shorter speech cannot be judged reliably
)
# Checks on each finished clip
CLIP = dict(max_click_ratio=3.0, max_fill_db=-6.0, min_fill_db=-90.0, peak_limit=0.98)
PHONE_MAX_SHORT_SHARE = 0.40  # share of a phone clip's chunks with 3 words or fewer

# Scoring prefers clips carrying what the KPIs punish. Used to rank abundant categories only.
SCORE_PATTERNS = {
    "digits": (r"(?:जीरो|ज़ीरो|वन|टू|थ्री|फोर|फाइव|सिक्स|सेवन|ऐट|एट|नाइन|शून्य|एक|दो|तीन|चार|पाँच|पांच|छह|सात|आठ|नौ)(?:\s+(?:जीरो|ज़ीरो|वन|टू|थ्री|फोर|फाइव|सिक्स|सेवन|ऐट|एट|नाइन|शून्य|एक|दो|तीन|चार|पाँच|पांच|छह|सात|आठ|नौ)){2,}", 4.0),
    "money": (r"रुपय|रुपए|रूपए|रूपये|रुपये|लाख|करोड़|करोड|हजार|हज़ार", 2.0),
    "bank": (r"बैंक|खाता|अकाउंट|यूपीआई|ओटीपी|लोन|ट्रांसफर|पेमेंट|बैलेंस|केवाईसी|एटीएम", 2.0),
    "date": (r"तारीख|जनवरी|फरवरी|मार्च|अप्रैल|जुलाई|अगस्त|सितंबर|अक्टूबर|नवंबर|दिसंबर|सोमवार|मंगलवार|बुधवार|गुरुवार|शुक्रवार|शनिवार|रविवार", 2.0),
    "correction": (r"सॉरी|माफ़ कीजिए|मतलब नहीं|नहीं नहीं|नहीं मतलब|गलती से", 3.0),
    "negation": (r"(?:^|\s)(?:नहीं|नही|मत)(?:\s|$)", 1.0),
    "condition": (r"(?:^|\s)(?:अगर|यदि|वरना|नहीं तो)\s", 1.5),
    "question": (r"(?:^|\s)(?:क्या|कब|कहाँ|कहां|कैसे|कितना|कितने|क्यों)\s", 1.0),
    "codemix": (r"प्लीज|सर|मैडम|ऑर्डर|कस्टमर|सर्विस|कॉल|मोबाइल|ऑनलाइन|टिकट|बुकिंग|कैंसल|डिलीवरी|रिफंड|एड्रेस|नंबर|फोन", 1.0),
}
