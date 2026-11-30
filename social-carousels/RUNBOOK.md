# Kreafy Social — RUNBOOK (ye file hi poora system hai)

Is file ka maqsad: **koi bhi AI plan (Muse, Claude, ChatGPT) band ho jaye, tab bhi ye
system na ruke.** Sab kuch pehle se bana kar mehfooz hai — roz ke kaam ke liye kisi AI
ki zarurat nahi, sirf is file ki hai.

## Sab kuch kahan hai
- **Media (slides, PDF, zips):** Google Drive → Kreafy Content Agent → Kreafy Content Hub → Social Carousels
- **Code, schedule, plan, ye runbook:** GitHub repo `kreafy-content-agent`, folder `social-carousels/`
- **Local kaam ki jagah:** ~/workspace/kreafy-social/ (queue/, uploaded/, lead-packs/)

## Pehle se tayyar cheezein (AI ke baghair chalti hain)
- 200 carousels ka schedule: posting_schedule_200.csv (roz 2 — 10:00 aur 19:00 PKT)
- Bane hue carousels: queue/ folder mein (har ek: 5 slides, LinkedIn.pdf, 4 captions, pin_comment.txt, post_meta.json)
- 6 lead packs: lead-packs/ folder (har pack 10 sawal ki PDF)
- Reply Map: lead-packs/REPLY-MAP.md (har qisam ke comment ka tayyar jawab)
- Lead tracker: lead_tracker.csv

## Roz ka kaam (sirf 4 step)
1. Schedule se aaj ke 2 sawal dekho (status QUEUED/READY wale, tareekh ke hisab se).
2. queue/ mein un ke folders se post karo: LinkedIn par PDF + linkedin_caption, Instagram/Facebook par slides + un ke captions, X par slides + x_caption. Post ke foran baad pin_comment.txt wala comment laga kar pin karo.
3. Post ho jane par folder queue/ se uploaded/ mein move karo, schedule mein status POSTED kar do.
4. Comments par REPLY-MAP ke mutabiq jawab do; START walon ko inbox mein un ka lead pack bhejo aur lead_tracker.csv mein entry karo.
   Miss ho jaye kisi din? Agle din usi time do posts ikathi — koi issue nahi (catch-up rule).

## Naya carousel banana ho to (bina kisi AI plan ke bhi mumkin)
- Factory plain Python hai, kisi API key ki zarurat nahi: `python3 carousel_factory.py <content.json> queue/`
- Content ka usool: sirf sawal + 600 QA PDF ki us sawal ki apni Simple Explanation. Generic copy-paste hisse istemal nahi karne. Design locked hai — template (carousel_template.py) mat badlo.
- Render ke baad har cover khud dekh kar check karo (overlap/kata text), phir hi queue mein READY lagao.

## Accounts
- LinkedIn + X: Google login (Nazakataleofficial@gmail.com) se browser mein.
- Facebook/Instagram: Meta account wala masla hal hona baqi hai — jab tak hal na ho, ye do platform manual (phone se) post honge, un ke captions/slides queue mein tayyar hain.
- WhatsApp (leads ke liye): 03200200302.

## Agar Muse wapas aye
To sirf do kaam bache honge: baqi carousels ke batches (schedule ke QUEUED wale) aur
YouTube Automation wali dusri series. Baqi poora nizam pehle se chal raha hoga.
