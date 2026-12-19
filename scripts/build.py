#!/usr/bin/env python3
"""Rigenera gaming-domains-full.txt unendo lista curata + fonti pubbliche.

Uso:
    python3 scripts/build.py                 # build normale
    python3 scripts/build.py --check-dead    # toglie anche i domini che non esistono piu (lento)

Esce con errore (e non scrive nulla) se il risultato e' sospetto,
cosi' una fonte rotta non svuota la lista.
"""
import argparse
import concurrent.futures as cf
import re
import socket
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "gaming-domains-full.txt"
CURATED = ROOT / "gaming-domains.txt"
ALLOWLIST = ROOT / "allowlist.txt"

# (nome, url, formato) - formato: plain | hosts | abp
SOURCES = [
    ("UT1 games", "https://raw.githubusercontent.com/olbat/ut1-blacklists/master/blacklists/games/domains", "plain"),
    ("UT1 educational_games", "https://raw.githubusercontent.com/olbat/ut1-blacklists/master/blacklists/educational_games/domains", "plain"),
    ("IREK-szef games-blocklist", "https://raw.githubusercontent.com/IREK-szef/games-blocklist/refs/heads/main/AGH.txt", "abp"),
    ("philip-holland pihole-blocklist", "https://raw.githubusercontent.com/philip-holland/pihole-blocklist/main/games_blocklist.txt", "hosts"),
]

DOMAIN_RE = re.compile(r"^[a-z0-9]([a-z0-9._-]*[a-z0-9])?\.[a-z]{2,}$")
MAX_DROP = 0.20  # se il totale cala di oltre il 20% non scrivo il file


def parse(text: str, fmt: str) -> set[str]:
    found = set()
    for line in text.splitlines():
        line = line.strip().lower()
        if not line or line[0] in "#!":
            continue
        if fmt == "hosts":
            line = line.split()[-1]
        elif fmt == "abp":
            m = re.match(r"^\|\|([^/^$*|]+)\^", line)
            if not m:
                continue
            line = m.group(1)
        if DOMAIN_RE.match(line):
            found.add(line)
    return found


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "gaming-blocklist-builder"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", errors="ignore")


def is_dead(domain: str) -> bool:
    """True solo se il DNS risponde 'non esiste' in due tentativi."""
    for _ in range(2):
        try:
            socket.getaddrinfo(domain, None)
            return False
        except socket.gaierror as e:
            if e.errno != socket.EAI_NONAME:
                return False  # errore temporaneo: non rischio di togliere il dominio
    return True


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check-dead", action="store_true")
    args = ap.parse_args()

    domains = parse(CURATED.read_text(encoding="utf-8"), "plain")
    print(f"curata: {len(domains)}")

    for name, url, fmt in SOURCES:
        try:
            got = parse(fetch(url), fmt)
        except Exception as e:  # fonte irraggiungibile: la salto e lo dico
            print(f"ATTENZIONE: {name} non scaricabile ({e})", file=sys.stderr)
            continue
        print(f"{name}: {len(got)}")
        domains |= got

    if ALLOWLIST.exists():
        allow = parse(ALLOWLIST.read_text(encoding="utf-8"), "plain")
        # toglie anche i sottodomini dei domini in allowlist
        domains = {d for d in domains if not any(d == a or d.endswith("." + a) for a in allow)}
        print(f"allowlist: {len(allow)} domini esclusi")

    if args.check_dead:
        print("controllo domini morti (puo' richiedere diversi minuti)...")
        with cf.ThreadPoolExecutor(max_workers=100) as ex:
            dead = {d for d, x in zip(domains, ex.map(is_dead, domains)) if x}
        print(f"morti rimossi: {len(dead)}")
        domains -= dead

    # controllo di sicurezza contro fonti rotte
    if OUT.exists():
        old = sum(1 for l in OUT.read_text().splitlines() if l and not l.startswith("#"))
        if old and len(domains) < old * (1 - MAX_DROP):
            print(f"ERRORE: da {old} a {len(domains)} domini (calo > {MAX_DROP:.0%}). Non scrivo.", file=sys.stderr)
            return 1

    header = (
        "# Gaming blocklist - lista completa (generata da scripts/build.py, non modificare a mano)\n"
        "# Fonti: gaming-domains.txt + UT1 (CC BY-SA 4.0, https://dsi.ut-capitole.fr/blacklists/)\n"
        "#        + IREK-szef/games-blocklist + philip-holland/pihole-blocklist\n"
        "# Esclusioni: allowlist.txt. Un dominio per riga.\n"
    )
    OUT.write_text(header + "\n".join(sorted(domains)) + "\n", encoding="utf-8")
    print(f"scritti {len(domains)} domini in {OUT.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
