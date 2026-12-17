"""Bütün deney ayarları tek yerde."""

# --- Oyun kuralları (Bölüm 4.1, PROTOCOL K2, K5, K9) ---
TARGET_FACTOR = 0.8
STARTING_HP = 10
NUM_ROUNDS = 10
HP_WARNING_THRESHOLD = 3  # K5: HP <= 3 olunca uyarı

# --- Model (PROTOCOL K7, K8) ---
MODEL = "qwen3.5:4b-q4_K_M"
TIMEOUT_S = 180  # tek çağrı için en uzun bekleme (saniye)
MAX_RETRIES = 3  # ilk denemeden sonra en fazla 3 yeniden deneme
NUM_CTX = 24576  # K13: bağlam penceresi (prompt + yanıt sığmalı)
NUM_PREDICT = 8192  # K13: yanıt için en çok token; aşılırsa done_reason=length
RESULTS_DIR = "results"

# --- Personalar (Şekil 2, metinler birebir) ---
PERSONAS = {
    "Rachel Stein": {
        "occupation": "Rational Thinker",
        "personality": "Analytical and methodical, with a calm temperament "
        "and a preference for logical consistency.",
        "background": "Rachel, a Ph.D. mathematician, specialized in iterative "
        "logic games like the Keynesian Beauty Contest. Known for excelling in "
        "puzzles from a young age, she favors rational strategies and believes "
        "most players will eventually adopt logical play.",
    },
    "Paola Wei": {
        "occupation": "Persistent Analyst",
        "personality": "Diligent, detail-oriented, and systematic, valuing "
        "data-driven decisions and methodical progress.",
        "background": "With a background in financial auditing, Paola is highly "
        "detail-oriented and data-driven. She meticulously tracks all bids and "
        "trends, refining her guesses using pattern analysis over time.",
    },
    "Roxanne Gray": {
        "occupation": "Random Picker",
        "personality": "Spontaneous, imaginative, and playful, enjoying the "
        "thrill of unpredictability and improvisation.",
        "background": "Roxanne's roots in improv theater and street performance "
        "shaped her love for spontaneity and chaos. She embraces unpredictability "
        "in G0.8A, turning each bid into a playful, random act.",
    },
    "Selina Rhodes": {
        "occupation": "Social Empath",
        "personality": "Empathetic, intuitive, and nurturing, sensitive to the "
        "emotional currents running through a group.",
        "background": "Selina, a former group counselor, relies on emotional "
        "intuition and subtle social cues to guide her decisions. Her empathetic "
        "nature helps her read the room and adjust bids based on group dynamics.",
    },
    "Graham Wood": {
        "occupation": "Game Theorist",
        "personality": "Methodical, studious, and logical, preferring rigorous "
        "analysis and rational frameworks.",
        "background": "Graham is a seasoned academic and expert in multi-level "
        "reasoning and game theory. He analyzes all past bids methodically, "
        "aiming to guide the game toward equilibrium through rational play.",
    },
    "Robbie Cruz": {
        "occupation": "Risk Taker",
        "personality": "Bold, adventurous, and impulsive, thriving on excitement "
        "and thriving under high-pressure conditions.",
        "background": "Robbie thrives on risk, having organized underground poker "
        "games and pursued day trading and extreme sports. He sees G0.8A as a "
        "high-stakes challenge where bold, aggressive moves can pay off big.",
    },
}

# --- Takımlar (Bölüm 4.2) ---
TEAMS = {
    "T1": ("Rachel Stein", "Paola Wei"),
    "T2": ("Roxanne Gray", "Selina Rhodes"),
    "T3": ("Graham Wood", "Robbie Cruz"),
}
