<p align="center">
  <img src="banner.svg" alt="Gaming Blocklist" width="100%">
</p>

<p align="center">
  <img alt="Domini" src="https://img.shields.io/badge/domini-~35.000-f43f5e?style=for-the-badge">
  <img alt="pfSense" src="https://img.shields.io/badge/pfSense-pfBlockerNG-6366f1?style=for-the-badge">
  <img alt="Pi-hole" src="https://img.shields.io/badge/Pi--hole-compatibile-10b981?style=for-the-badge">
  <img alt="Licenza" src="https://img.shields.io/badge/licenza-CC%20BY--SA%204.0-f59e0b?style=for-the-badge">
</p>

# 🎮 Gaming Blocklist

Liste di domini per bloccare **giochi online, portali di giochi browser, launcher, piattaforme di streaming gaming e casino/scommesse** a livello DNS. Pensate per **pfSense (pfBlockerNG)**, ma funzionano anche con Pi-hole, AdGuard Home, Unbound e simili.

Utile per controllo parentale, scuole, biblioteche, uffici e reti ospiti.

## 📦 File

| File | Contenuto | Uso consigliato |
|------|-----------|-----------------|
| `gaming-domains.txt` | Lista curata a mano (~170 domini): Steam, Epic, Battle.net, Roblox, Twitch, Discord, casino... | Rete domestica, meno falsi positivi |
| `gaming-domains-full.txt` | Lista completa (~35.000 domini): la curata + UT1 + altre liste pubbliche | Blocco massimo (scuole, uffici) |

Formato: **un dominio per riga**, i commenti iniziano con `#`.

## 🧭 Come funziona

<p align="center">
  <img src="flow.svg" alt="Schema del blocco DNS" width="90%">
</p>

Il client chiede l'indirizzo di un sito al DNS di pfSense. Se il dominio è in lista, la risposta è `0.0.0.0` e il sito non si apre. Altrimenti la richiesta passa normalmente.

## 🚀 Installazione su pfSense (pfBlockerNG-devel)

1. Apri il file su GitHub, clicca **Raw** e copia l'URL.
2. Vai in **Firewall → pfBlockerNG → DNSBL → DNSBL Groups → Add**.
3. Imposta:
   - **Name**: `Gaming`
   - **Source Definitions**: Format `Domain`, URL = link Raw, State `ON`
   - **List Action**: `Unbound`
   - **Update Frequency**: `Once a day`
4. **Save**, poi **Update → Force Reload**.
5. Verifica con `nslookup poki.com` da un PC della rete: deve rispondere `0.0.0.0`.

> 💡 In alternativa, pfBlockerNG-devel include già le categorie DNSBL del progetto UT1 (`Games`).

### Pi-hole / AdGuard Home

Aggiungi l'URL Raw come lista (*Adlists* in Pi-hole, *DNS blocklists* in AdGuard Home) e aggiorna.

## 🛡️ Evitare i bypass

Il blocco DNS si aggira facilmente. Per renderlo efficace:

- Obbliga i client a usare il DNS di pfSense (redirect NAT della porta 53) e **blocca la porta 53 e 853 verso l'esterno**.
- Blocca **DNS over HTTPS** (lista DoH di pfBlockerNG o di [hagezi](https://github.com/hagezi/dns-blocklists)).
- Blocca VPN e proxy anonimi con le relative liste.
- Disattiva su browser e dispositivi i DNS sicuri personalizzati, se possibile.

## ⚠️ Falsi positivi

Alcuni domini sono condivisi con servizi non legati ai giochi (CDN, `discord.com`, `ea.com`, `ign.com`, `chess.com`...). Se qualcosa smette di funzionare, controlla gli **Alerts** di pfBlockerNG e aggiungi il dominio alla whitelist. Apri anche una Issue, così lo valutiamo.

## 🤝 Contribuire

- Hai trovato un sito di giochi non bloccato? Apri una **Issue** o una **Pull Request** con il dominio.
- Un dominio per riga, senza `http://`, senza `www.` e senza percorsi.
- Prima di proporre un dominio, controlla che non sia già in lista.

## 📚 Fonti e crediti

- [UT1 Blacklists](https://dsi.ut-capitole.fr/blacklists/) – Université Toulouse Capitole (categorie `games` ed `educational_games`), licenza CC BY-SA 4.0. Mirror: [olbat/ut1-blacklists](https://github.com/olbat/ut1-blacklists)
- [IREK-szef/games-blocklist](https://github.com/IREK-szef/games-blocklist)
- [philip-holland/pihole-blocklist](https://github.com/philip-holland/pihole-blocklist)
- Lista curata: questo repository

## 📄 Licenza

Poiché `gaming-domains-full.txt` include dati UT1, l'intero repository è rilasciato con licenza
[**CC BY-SA 4.0**](https://creativecommons.org/licenses/by-sa/4.0/): puoi usare e modificare le liste, citando le fonti e mantenendo la stessa licenza.

Le liste sono fornite così come sono, senza garanzie. Controlla sempre i risultati prima di usarle in produzione.
