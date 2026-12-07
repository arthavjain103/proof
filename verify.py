import logging
import os
from pathlib import Path
import smtplib
import socket
import time
import dns.resolver
import pandas as pd
import requests

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("email_verifier")

BASE_DIR = Path(__file__).resolve().parent
IN_CSV = BASE_DIR / "serper_filtered_emails.csv"
OUT_CSV = BASE_DIR / "verified_candidates.csv"


def build_resolver() -> dns.resolver.Resolver:
    res = dns.resolver.Resolver(configure=False)
    res.nameservers = ["8.8.8.8", "1.1.1.1", "8.8.4.4"]
    res.timeout = 4.0
    res.lifetime = 8.0
    return res


RESOLVER = build_resolver()


def get_mx_hosts(domain: str) -> list[str]:
    try:
        answers = RESOLVER.resolve(domain, "MX")
        return [str(r.exchange).rstrip(".") for r in sorted(answers, key=lambda x: x.preference)]
    except Exception as exc:
        logger.debug(f"MX lookup failed for {domain}: {type(exc).__name__}: {exc}")
        return []


def check_catch_all(domain: str, mx_hosts: list[str]) -> str:
    """Returns 'catch_all', 'rejects_fake', 'port25_blocked', or 'inconclusive'."""
    if not mx_hosts:
        return "no_mx"
    fake_addr = f"nonexistent.probe.948271@{domain}"
    for host in mx_hosts[:2]:
        try:
            with smtplib.SMTP(host, 25, timeout=5) as server:
                server.helo("verify.local")
                server.mail("probe@verify.local")
                code, _ = server.rcpt(fake_addr)
                if code in (250, 251):
                    return "catch_all"
                if code in (550, 551, 552, 553, 554):
                    return "rejects_fake"
        except (socket.timeout, ConnectionRefusedError, OSError):
            # Residential/ISP networks often block outbound port 25
            return "port25_blocked"
        except smtplib.SMTPException:
            continue
    return "inconclusive"


def serper_exact_email_search(candidates: list[str], api_key: str) -> list[str]:
    """Searches exact quoted candidate emails via Serper."""
    if not candidates or not api_key:
        return []
    quoted = " OR ".join(f'"{c}"' for c in candidates[:4])
    resp = requests.post(
        "https://google.serper.dev/search",
        headers={"X-API-KEY": api_key, "Content-Type": "application/json"},
        json={"q": quoted, "num": 5},
        timeout=(10, 25),
    )
    resp.raise_for_status()
    data = resp.json()
    blob = " ".join(
        f"{item.get('title', '')} {item.get('snippet', '')} {item.get('link', '')}"
        for item in data.get("organic", [])
    ).lower()
    return [c for c in candidates if c.lower() in blob]


def parse_emails(val: str) -> list[str]:
    if not val or val.strip().lower() == "nan":
        return []
    return [e.strip() for e in val.split(";") if e.strip() and "@" in e]


def main() -> None:
    if not IN_CSV.exists():
        logger.error(f"Input CSV nahi mili: {IN_CSV}")
        return

    api_key = os.getenv("SERPER_API_KEY") or "5ba0a21334512941969f86cecad9eb6caf14c8ea"
    df = pd.read_csv(IN_CSV, keep_default_na=False)
    logger.info(f"Loaded {len(df)} rows from {IN_CSV}")

    mx_cache: dict[str, tuple[list[str], str]] = {}
    out_rows = []

    for idx, (_, row) in enumerate(df.iterrows(), start=1):
        company = str(row.get("company", "")).strip()
        domain = str(row.get("domain", "")).strip().lower()
        matched = parse_emails(str(row.get("matched_founder_emails", "")))
        candidates = parse_emails(str(row.get("candidate_patterns", "")))

        if domain not in mx_cache:
            mx_hosts = get_mx_hosts(domain)
            catch_all = check_catch_all(domain, mx_hosts)
            mx_cache[domain] = (mx_hosts, catch_all)
        mx_hosts, catch_all = mx_cache[domain]

        exact_web_hits = []
        if not matched and candidates:
            try:
                exact_web_hits = serper_exact_email_search(candidates, api_key)
                time.sleep(0.5)
            except Exception as exc:
                logger.warning(f"  [{idx}] Exact Serper search failed for {company}: {exc}")

        final_emails = matched or exact_web_hits or candidates[:2]
        if matched:
            confidence = "high_snippet_match"
        elif exact_web_hits:
            confidence = "high_exact_web_match"
        elif not mx_hosts:
            confidence = "invalid_no_mx"
        else:
            confidence = "medium_mx_valid_pattern"

        logger.info(
            f"[{idx}/{len(df)}] {company} ({domain}) | MX={len(mx_hosts)} ({mx_hosts[0] if mx_hosts else 'none'}) | "
            f"{confidence} -> {', '.join(final_emails)}"
        )

        out_rows.append({
            "rank": row.get("rank"),
            "company": company,
            "founders": row.get("founders"),
            "domain": domain,
            "mx_found": bool(mx_hosts),
            "primary_mx": mx_hosts[0] if mx_hosts else "",
            "smtp_probe": catch_all,
            "exact_web_verified": "; ".join(exact_web_hits),
            "recommended_emails": "; ".join(final_emails),
            "confidence": confidence,
        })

    pd.DataFrame(out_rows).to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
    logger.info(f"Saved verification output to {OUT_CSV}")


if __name__ == "__main__":
    main()