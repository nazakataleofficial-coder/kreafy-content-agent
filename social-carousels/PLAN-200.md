# Kreafy Social — 200 Carousels Plan (Vibe Coding Series)

## Demand (user, 2026-11-30)
- 600 Q&A PDF se 200 carousels, locked v4 style (cream/orange, Archivo Black + Poppins + Pacifico, hook cover formula).
- Har carousel ke saath chaaron platforms ka data: LinkedIn (PDF + caption), Instagram (slides + caption), Facebook (slides + caption), X (slides + caption).
- System bilkul free: data Google Drive par, code + schedule GitHub repo (kreafy-content-agent) mein.
- Roz 2 posts (10:00 aur 19:00 PKT), schedule: posting_schedule_200.csv — 2026-12-01 se 2027-03-10 (100 din).
- Vibe Coding series ke baad YouTube Automation series isi system par bane gi.

## Timeline + Zero-Error Rule (user, 2026-11-30)
- Baqi 188 = 19 batches (10-10 ke). Roz 2 batches ki raftaar se takreeban **10 din — 10 Dec 2026 tak 200 mukammal** karne ka plan hai. Posting sirf roz 2 hai, is liye bank hamesha schedule se aage rahe ga.
- **Zero-error demand:** sawal-jawab mein bhi ghalti nahi, design mein bhi nahi — 1% chance bhi nahi rakhna. Is ke liye teen checks lazmi hain har batch par: (1) Content check — sirf sawal + us ki apni verified explanation, generic copy-paste hisse istemal nahi, koi jhoota dawa/statistic nahi; (2) Design check — locked template se render, phir har cover + slides khud dekh kar verify (overlap/kata text/sticker), ghalti mile to fix + dobara render; (3) Package check — slides, PDF, 4 captions, pin comment, meta sab mojood hon.

## Status (2026-11-30)
- READY: 12 carousels (Q17, Q8 + Batch 1 ke 10: Q1, Q2, Q11, Q13, Q21, Q22, Q28, Q37, Q39, Q49) — har ek ke 5 slides + LinkedIn.pdf + 4 captions.
- QUEUED: 188 — batches mein bane ge (har batch 10, factory: carousel_factory.py + content JSON).
- Drive upload: zip tayyar (kreafy-carousels-ready-12.zip), Drive connection is device par pending hai — connect hote hi "Kreafy Content Hub / 03-Ready" mein jayega.
- Posting abhi shuru nahi hui — pehli post user ki final ijazat ke baad.

## Folder nizam (user, 2026-11-30)
- `queue/` — jo tayyar hai aur post hona baqi hai. Abhi 12 carousels yahan hain.
- `uploaded/` — jo post ho gaya, us ka folder yahan move ho jata hai (archive, dobara post nahi hota).

## Har post ka mukammal package (lazmi)
5 slides + LinkedIn.pdf + 4 captions + **pin_comment.txt** (topic wala pin comment, post ke foran baad lagana hai) + **post_meta.json** (SEO hashtags, topic, har platform ki checklist). Captions mein SEO optimized hashtags pehle se hain; factory aage ke batches mein pin comment aur meta khud bana de gi.

## Catch-up rule (user, 2026-11-30)
Agar kisi din kisi wajah se kisi platform par post upload na ho, to koi issue nahi — **agle din usi time par do posts ikathi** ja sakti hain. Schedule CSV ki har row mein ye note likha hai.

## Daily flow (posting shuru hone ke baad)
1. Schedule CSV se aaj ke 2 sawal (queue/ se).
2. Un ke folders se chaaron platforms par post (LinkedIn/X browser login ready hai; FB/IG login pending) + pin comment lazmi.
3. Post ke baad folder uploaded/ mein move + meta mein status POSTED + date.
