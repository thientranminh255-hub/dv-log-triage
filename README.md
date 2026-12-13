# dv-log-triage
# dv-log-triage

[Tiếng Việt](README.vi.md)

An LLM-based triage assistant for design verification (DV). It reads a simulation log and
classifies the **root cause** of the failure, then suggests the next debugging step.

Built as a learning project while working on UART and AXI4-Lite verification (SystemVerilog / UVM).

## Example

```bash
python classify.py logs/uart_baud_mismatch.log
```

```json
{
  "category": "baud_rate_mismatch",
  "module": "uart",
  "reason": "The driver sent data at 115200 baud but the monitor sampled at 9600 baud.",
  "next_step": "Check the configuration registers and clock dividers of the transmitter and receiver."
}
```

## Categories

| Category | Meaning |
|---|---|
| `baud_rate_mismatch` | Transmitter and receiver use different baud rates or divisors |
| `address_decode_error` | Access to a wrong or unmapped register address |
| `handshake_timeout` | A VALID/READY handshake never completes |
| `fifo_overflow` | Data written into a full FIFO or lost |
| `no_error` | Test passed (info/warning messages only) |
| `other` | Any failure without direct evidence for the categories above (reset, clock, parity, compile errors...) |

## How it works

1. The log is sent to a Gemini model with a system prompt that defines each category.
2. The model must return JSON that follows a fixed schema (category, module, reason, next_step).
3. `evaluate.py` compares the predicted category with hand-written labels and reports accuracy.

The prompt asks for the root cause rather than the symptom, and requires direct evidence
for a specific category. A generic word such as "mismatch" is not treated as evidence.

## Setup

```bash
git clone https://github.com/thientranminh255-hub/dv-log-triage.git
cd dv-log-triage
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # then put your Gemini API key in .env
```

## Usage

```bash
python classify.py <logfile>                 # classify one log
python classify.py <logfile> --lang vi       # explanation in Vietnamese (category stays in English)
python evaluate.py                           # accuracy on logs/ with labels.json
python evaluate.py logs_heldout labels_heldout.json
python list_models.py                        # models available for your API key
```

Settings in `.env`: `GEMINI_API_KEY`, `GEMINI_MODEL`, `TRIAGE_LANG` (`en` or `vi`).

## Evaluation

All logs are **synthetic**, written by hand to imitate UVM/SVA output.

| Prompt version | Dev set (13 logs) | Held-out set (6 logs) | Notes |
|---|---|---|---|
| v1 | 13/13 | 5/6 | `parity_fail.log` was classified as `baud_rate_mismatch` in 5 of 5 runs, because the word "mismatch" was treated as evidence |
| v2 | 13/13 | 6/6 | Added a definition for each category and a direct-evidence rule |

Model used: `<model name>`, evaluated on `<date>`.

Other models tried on the first 5 logs: `gemini-3.5-flash-lite`, `gemini-3.8-flash`,
`gemini-4-hydrogen` all reached 5/5.

## Limitations

- All logs are synthetic and short. Real simulator output (Questa, VCS, Vivado) is noisier and has not been tested yet.
- The held-out set was seen before the v2 prompt was written, so the v2 result on it is **not an unbiased estimate**.
- Six categories only, and 19 logs in total, so the accuracy numbers have wide uncertainty.
- Labels were written by one person; some logs are ambiguous (for example, clock-gating failures can look like handshake timeouts).

## Roadmap

- [ ] Add logs from real UART / AXI4-Lite testbenches with injected bugs
- [ ] Build a fresh held-out set after the prompt is frozen
- [ ] Compare models on cost, latency and accuracy
- [ ] Extract only the relevant error lines for very long logs