import logging
import os
from pathlib import Path
import re
import time
import pandas as pd
import requests

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("serper_founder_emails")

BASE_DIR = Path(__file__).resolve().parent
CANDIDATE_CSV_PATHS = [
    BASE_DIR / "verified_shortlist_v2.csv",
    Path.cwd() / "verified_shortlist_v2.csv",
    Path.home() / "Downloads" / "verified_shortlist_v2.csv",
]

GENERIC_PREFIXES = (
    "info@",
    "support@",
    "careers@",
    "jobs@",
    "hello@",
    "contact@",
    "hr@",
    "admin@",
    "sales@",
    "team@",
    "developers@",
    "dev@",
    "founders@",
    "founder@",
    "press@",
    "media@",
    "billing@",
    "accounts@",
    "noreply@",
    "no-reply@",
)


def resolve_csv_path() -> Path:
    for p in CANDIDATE_CSV_PATHS:
        if p.exists():
            return p
    raise FileNotFoundError(
        "verified_shortlist_v2.csv nahi mili. Checked paths: "
        + ", ".join(str(p) for p in CANDIDATE_CSV_PATHS)
    )


def clean_name_tokens(founder_str: str) -> list[tuple[str, str]]:
    """Returns [(first_name, last_name), ...] for each founder in founder_hint."""
    if not founder_str or founder_str.lower() == "nan":
        return []
    pairs = []
    for raw_name in str(founder_str).split(","):
        cleaned = re.sub(r"\(.*?\)", "", raw_name).strip().lower()
        tokens = [re.sub(r"[^a-z]", "", t) for t in cleaned.split()]
        tokens = [t for t in tokens if t]
        if not tokens:
            continue
        first = tokens[0]
        last = tokens[-1] if len(tokens) > 1 else ""
        pairs.append((first, last))
    return pairs


def generate_patterns(founder_pairs: list[tuple[str, str]], domain: str) -> list[str]:
    """Generates candidate work email patterns for founders."""
    patterns = []
    seen = set()
    for first, last in founder_pairs:
        cands = [f"{first}@{domain}"]
        if last and last != first:
            cands.extend([
                f"{first}.{last}@{domain}",
                f"{first[0]}{last}@{domain}",
                f"{first}_{last}@{domain}",
            ])
        for c in cands:
            if c not in seen:
                seen.add(c)
                patterns.append(c)
    return patterns


def filter_founder_emails(
    matches: list[str], founder_pairs: list[tuple[str, str]]
) -> tuple[list[str], list[str]]:
    """
    Splits domain email matches into:
    - founder_matched: non-generic emails starting with a founder's first name
    - other_non_generic: other non-generic emails seen in snippets
    """
    first_names = {first for first, _ in founder_pairs if len(first) > 1}
    founder_matched = []
    other_non_generic = []

    for email in matches:
        if email.startswith(GENERIC_PREFIXES):
            continue
        local_part = email.split("@", 1)[0]
        if any(local_part.startswith(fn) for fn in first_names):
            founder_matched.append(email)
        else:
            other_non_generic.append(email)

    return founder_matched, other_non_generic


def post_with_retry(url: str, payload: dict, headers: dict, max_retries: int = 3) -> dict:
    for attempt in range(1, max_retries + 1):
        start = time.perf_counter()
        try:
            resp = requests.post(url, json=payload, headers=headers, timeout=(10, 30))
            elapsed = time.perf_counter() - start

            if resp.status_code == 429:
                wait_s = int(resp.headers.get("retry-after", 10 * attempt))
                logger.warning(
                    f"Attempt {attempt}/{max_retries}: 429 Rate Limit ({elapsed:.2f}s). Sleeping {wait_s}s..."
                )
                time.sleep(wait_s)
                continue

            if resp.status_code >= 500:
                wait_s = 2 * attempt
                logger.warning(
                    f"Attempt {attempt}/{max_retries}: Server {resp.status_code} ({elapsed:.2f}s). Retrying in {wait_s}s..."
                )
                time.sleep(wait_s)
                continue

            resp.raise_for_status()
            return resp.json()

        except requests.exceptions.Timeout:
            elapsed = time.perf_counter() - start
            wait_s = 2 * attempt
            logger.warning(
                f"Attempt {attempt}/{max_retries}: Timeout after {elapsed:.2f}s. Retrying in {wait_s}s..."
            )
            if attempt == max_retries:
                raise
            time.sleep(wait_s)

        except requests.exceptions.RequestException as exc:
            elapsed = time.perf_counter() - start
            logger.error(f"Attempt {attempt}/{max_retries}: Request error ({elapsed:.2f}s): {exc}")
            if attempt == max_retries:
                raise
            time.sleep(2 * attempt)

    raise RuntimeError("Max retries exceeded")


def main() -> None:
    api_key = os.getenv("SERPER_API_KEY") or "5ba0a21334512941969f86cecad9eb6caf14c8ea"
    csv_path = resolve_csv_path()
    out_path = BASE_DIR / "serper_filtered_emails.csv"

    logger.info(f"Loading CSV from: {csv_path}")
    df = pd.read_csv(csv_path, keep_default_na=False)
    total = len(df)
    logger.info(f"Running for ALL {total} rows...")

    # Resume support: agar pehle se partial output file hai to processed ranks skip karega
    existing_map: dict[str, dict] = {}
    if out_path.exists():
        prev_df = pd.read_csv(out_path, keep_default_na=False)
        for _, r in prev_df.iterrows():
            if not str(r.get("status", "")).startswith("error:"):
                existing_map[str(r.get("rank"))] = r.to_dict()
        if existing_map:
            logger.info(f"Found {len(existing_map)} already processed rows in {out_path}; skipping them.")

    url = "https://google.serper.dev/search"
    headers = {
        "X-API-KEY": api_key,
        "Content-Type": "application/json",
    }

    rows_out = []
    for idx, (_, row) in enumerate(df.iterrows(), start=1):
        rank_key = str(row.get("rank"))
        if rank_key in existing_map:
            rows_out.append(existing_map[rank_key])
            continue

        company = str(row.get("name", "")).strip()
        founder_hint = str(row.get("founder_hint", "")).strip()
        domain = str(row.get("domain", "")).split(",")[0].strip().lower()

        founder_pairs = clean_name_tokens(founder_hint)
        candidates = generate_patterns(founder_pairs, domain)
        primary_founder_raw = founder_hint.split(",")[0].strip()
        query = f'"{primary_founder_raw}" "@{domain}" OR "{domain}" email'

        logger.info(f"[{idx}/{total}] {company} | Founders: {founder_hint} | Domain: {domain}")
        try:
            data = post_with_retry(url, {"q": query, "num": 5}, headers=headers, max_retries=3)
            organic = data.get("organic", [])
            blob = " ".join(
                f"{item.get('title', '')} {item.get('snippet', '')}" for item in organic
            )
            pattern = rf"[a-zA-Z0-9._%+-]+@{re.escape(domain)}"
            raw_matches = sorted(set(m.lower() for m in re.findall(pattern, blob)))

            founder_emails, other_emails = filter_founder_emails(raw_matches, founder_pairs)

            if founder_emails:
                status = "verified_snippet_match"
                logger.info(f"  -> MATCHED founder email: {', '.join(founder_emails)}")
            else:
                status = "pattern_fallback"
                logger.info(
                    f"  -> No direct founder email in snippet (raw={raw_matches}, other={other_emails}). "
                    f"Fallback: {', '.join(candidates[:2])}"
                )

            rows_out.append({
                "rank": row.get("rank"),
                "company": company,
                "founders": founder_hint,
                "domain": domain,
                "matched_founder_emails": "; ".join(founder_emails),
                "other_non_generic_emails": "; ".join(other_emails),
                "candidate_patterns": "; ".join(candidates),
                "status": status,
            })

        except Exception as exc:
            logger.error(f"  -> Row {idx} failed ({company}): {type(exc).__name__}: {exc}")
            rows_out.append({
                "rank": row.get("rank"),
                "company": company,
                "founders": founder_hint,
                "domain": domain,
                "matched_founder_emails": "",
                "other_non_generic_emails": "",
                "candidate_patterns": "; ".join(candidates),
                "status": f"error: {type(exc).__name__}",
            })

        # Har 25 rows par checkpoint save karein
        if idx % 25 == 0:
            pd.DataFrame(rows_out).to_csv(out_path, index=False, encoding="utf-8-sig")
            logger.info(f"Checkpoint saved ({len(rows_out)}/{total} rows) -> {out_path}")

        time.sleep(0.5)

    pd.DataFrame(rows_out).to_csv(out_path, index=False, encoding="utf-8-sig")
    matched_count = sum(1 for r in rows_out if r["status"] == "verified_snippet_match")
    logger.info(
        f"Completed ALL {len(rows_out)} rows. Direct matches: {matched_count}, "
        f"Pattern fallbacks: {len(rows_out) - matched_count}. Saved to: {out_path}"
    )


if __name__ == "__main__":
    main()