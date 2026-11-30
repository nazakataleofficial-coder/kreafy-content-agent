# Auto-Poster — Setup Guide (Route 2)

Ye system `posting_schedule_200.csv` se due posts utha kar chaaron platforms
(Facebook Page, LinkedIn profile, Instagram, X) par **official APIs** se post
karta hai. GitHub Actions har 30 minute mein `poster.py` chalata hai.
Koi per-post permission nahi, koi AI subscription nahi.

**Hifazati usool:**
- Tokens **kabhi chat/email mein mat bhejo**. Har token sirf GitHub repo ke
  **Settings → Secrets and variables → Actions → Secrets** page par khud paste hoga.
- Jab tak setup mukammal na ho, repo variable `AUTO_POSTER_MODE` ko `dry-run`
  rakho. Sab platforms test ho jayen to hi `live` karo.

---

## GitHub Secrets ki fehrist (Secrets tab)

| Secret | Kahan se mile ga | Zindagi |
|---|---|---|
| `LINKEDIN_ACCESS_TOKEN` | LinkedIn developer app → OAuth consent ke baad | 60 din |
| `META_PAGE_ACCESS_TOKEN` | Meta Graph API Explorer → long-lived → Page token | Kabhi expire nahi |
| `META_PAGE_ID` | Facebook Page → About / Page settings | — |
| `META_IG_USER_ID` | Graph API: Page se linked IG account ki ID | — |
| `X_API_KEY` | X developer console → App → Keys and tokens | Expire nahi |
| `X_API_SECRET` | Wahi page | Expire nahi |
| `X_ACCESS_TOKEN` | Wahi page (Read+Write permission ke BAAD generate karna) | Expire nahi |
| `X_ACCESS_TOKEN_SECRET` | Wahi page | Expire nahi |

## GitHub Variables ki fehrist (Variables tab — ye secret nahi)

| Variable | Value |
|---|---|
| `AUTO_POSTER_MODE` | pehle `dry-run`, setup ke baad `live` |
| `LINKEDIN_TOKEN_ISSUED_ON` | jis din LinkedIn connect kiya, YYYY-MM-DD (din-50 alert ke liye) |
| `LINKEDIN_API_VERSION` | setup ke waqt current version (masalan `202502`) |
| `META_GRAPH_VERSION` | setup ke waqt current version (masalan `v21.0`) |

---

## Har platform — user ko kya karna hai (khulasa)

### Pehle 3 faislay (~15 minute, sirf clicks)
1. **Facebook Page** hai ya sirf profile? Page na ho to bana lo (API posting sirf Page par hoti hai).
2. **Instagram** ko Creator/Business mein badlo aur Facebook Page se link karo.
3. **LinkedIn Company Page** bana lo agar nahi hai (developer app ke liye lazmi hai — post phir bhi profile par hogi).

### Meta — Facebook + Instagram (~30–45 minute, login + clicks, koi review nahi)
1. developers.facebook.com par apne Facebook account se login → My Apps → Create App.
2. Graph API Explorer mein apni app select karke ye permissions lo:
   `pages_manage_posts`, `pages_read_engagement`, `instagram_content_publish`, `instagram_basic`.
3. Short token ko long-lived user token mein badlo, phir us se Page token nikalo.
   Token Debugger (developers.facebook.com/tools/debug/accesstoken) mein expiry **"Never"** verify karo.
4. Page ID aur IG user ID note karo. Token + IDs GitHub Secrets mein khud paste karo.
   *(App sirf apne Page ke liye hai — development mode mein kaam chal jayega, App Review nahi chahiye.)*

### LinkedIn (~20 minute, login + clicks, koi review nahi)
1. linkedin.com/developers par login → Create app → apni Company Page select karo.
2. Products tab se **"Sign In with LinkedIn using OpenID Connect"** aur **"Share on LinkedIn"** add karo (self-serve, foran mil jate hain).
3. Auth tab mein redirect URL wohi dalo jo setup ke waqt diya jayega.
4. Consent wale link ko browser mein kholo → **Allow** dabao → token banta hai → GitHub Secret mein paste karo, aur `LINKEDIN_TOKEN_ISSUED_ON` variable mein aaj ki date likho.
5. **Har ~55 din:** poster khud alert de ga (GitHub issue khule ga) — wahi consent 2 minute mein dobara karna hai, naya token Secret mein badal dena hai. Bas. Per-post kuch nahi karna.

### X (~20 minute + chhota sa kharcha)
1. developer.x.com / console.x.com par account + project + app banao.
2. Pay-per-use credits load karo (card lage ga, ~$5–10) aur **auto-recharge ON** karo.
3. App permissions ko **Read and Write** par set karo — is ke BAAD Access Token + Secret **dobara generate** karo (purane tokens read-only reh jate hain).
4. Chaaron keys GitHub Secrets mein paste karo.
5. **Rule:** X post mein link NAHI jayega (link wali post ~13 guna mehngi hai). Script link wali caption ko khud rok de ga.

---

## Content ki shart

Poster tabhi kaam kare ga jab `queue/` ke packages **repo ke andar** hon
(`social-carousels/queue/...`), kyun ke GitHub Actions sirf repo ki files dekh
sakta hai aur Instagram ko public image URLs chahiyein (repo public hai).
Packages ko repo mein lana setup ka alag qadam hai.

## Chalana / band karna

- **Test (dry-run):** Actions tab → "Kreafy Auto Poster" → Run workflow.
  Log mein har due post ke liye `[DRY-RUN]` line aye gi, kuch post nahi hoga.
- **Live karna:** Variables tab mein `AUTO_POSTER_MODE` = `live`.
- **Band karna:** `AUTO_POSTER_MODE` = `dry-run` kar do, ya workflow ko
  Actions tab se Disable kar do. Posts queue mein mehfooz rahen gi.
- **Saboot:** har post ki receipt `receipts.jsonl` mein, status
  `posted_state.json` + CSV mein, aur posted folder `uploaded/` mein chala jata hai.
