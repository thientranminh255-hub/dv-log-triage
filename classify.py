import json
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

# Output language for the explanation fields: "en" (default) or "vi"
LANG = os.getenv("TRIAGE_LANG", "en")
LANG_RULE = {
    "en": "Write the module, reason and next_step fields in English.",
    "vi": "Viết các trường module, reason và next_step bằng tiếng Việt.",
}

CATEGORIES = [
    "baud_rate_mismatch",
    "address_decode_error",
    "handshake_timeout",
    "fifo_overflow",
    "no_error",
    "other",
]

CATEGORY_HELP = {
    "baud_rate_mismatch": "transmitter and receiver use different baud rates or clock divisors "
                          "(evidence: baud, divisor or bit-timing values in the log)",
    "address_decode_error": "access to a wrong or unmapped register address (evidence: DECERR/SLVERR, "
                            "address outside the register map, read from the wrong offset)",
    "handshake_timeout": "a VALID/READY handshake that never completes (evidence: timeout waiting for READY)",
    "fifo_overflow": "data written into a full FIFO or lost because of a full buffer",
    "no_error": "the test passed; only info or warning messages",
    "other": "any failure without direct evidence for the categories above "
             "(for example reset, clock, configuration or compile problems)",
}

SYSTEM = (
    "You are a design verification assistant. "
    "Read the simulation log and classify the ROOT CAUSE of the failure, not the symptom. "
    "When several errors appear in sequence, the earliest error is usually the cause "
    "and later ones are consequences. "
    "Categories:\n"
    + "\n".join(f"- {k}: {v}" for k, v in CATEGORY_HELP.items())
    + "\nChoose a specific category only when the log contains direct evidence for it. "
    "A generic word such as 'mismatch' is not evidence. "
    "If the evidence is missing or ambiguous, choose other. "
    "The category value must always stay in English."
)
SCHEMA = {
    "type": "object",
    "properties": {
        "category": {"type": "string", "enum": CATEGORIES},
        "module": {"type": "string"},
        "reason": {"type": "string"},
        "next_step": {"type": "string"},
    },
    "required": ["category", "module", "reason", "next_step"],
}


def classify_log(log_text: str, lang: str = None, retries: int = 4) -> dict:
    """Send a log to the model and return the classification as a dict."""
    lang = lang or LANG
    system = SYSTEM + " " + LANG_RULE.get(lang, LANG_RULE["en"])
    for attempt in range(retries):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=log_text,
                config=types.GenerateContentConfig(
                    system_instruction=system,
                    response_mime_type="application/json",
                    response_schema=SCHEMA,
                    temperature=0,
                ),
            )
            return json.loads(response.text)
        except genai.errors.ServerError:
            if attempt == retries - 1:
                raise
            time.sleep(5 * (attempt + 1))  # wait 5s, 10s, 15s then retry


if __name__ == "__main__":
    # Usage: python classify.py <logfile> [--lang vi|en]
    args = sys.argv[1:]
    lang = None
    if "--lang" in args:
        i = args.index("--lang")
        lang = args[i + 1]
        del args[i:i + 2]
    result = classify_log(Path(args[0]).read_text(), lang=lang)
    print(json.dumps(result, indent=2, ensure_ascii=False))