# Two-minute demo script

Set up beforehand: server running, box on Wi-Fi, web page on the projector showing the ledger, `POST /reset`.

| Time | Do / say | Audience sees / hears |
|---|---|---|
| 0:00–0:15 | "Ramesh-bhai runs a kirana. His credit book is a paper khata, and his hands are always busy. Meet the box." Hold up the box. | |
| 0:15–0:35 | Hold button: **"Ramesh ka 240 udhaar, 2 Aashirvaad 5kg bik gaye."** | Box: *"Ramesh के खाते में 240 रुपये उधार लिखा… 2 Aashirvaad Atta 5kg की बिक्री दर्ज, 570 रुपये।"* Page: two parsed actions, Ramesh ₹240, atta stock 12→10. |
| 0:35–0:50 | Switch language: **"Lakshmi 300 kottru."** | Kannada reply; Lakshmi's ₹1,200 opening due drops to ₹900. |
| 0:50–1:05 | **"Murugan ku 200 kadan."** | Tamil reply. "Same box, the owner's own language, no menu." |
| 1:05–1:20 | **"Fatima ko 3 Parle-G udhaar pe diye."** | One sentence = a credit sale: stock down and udhaar up together. |
| 1:20–1:35 | **"Suresh ka kitna baaki hai?"** | *"Suresh का कुल बाकी 350 रुपये है।"* (lookup without touching a phone) |
| 1:35–1:55 | **"Aaj ka hisaab."** Click *Share summary on WhatsApp*, then one *Remind* link. | Spoken day total; WhatsApp opens with the summary and a polite pre-filled reminder. |
| 1:55–2:00 | "About ₹1,000 of hardware, four languages, and if the AI is down it falls back to offline rules so the counter keeps working." | |

Backup if the network fails: `KIRANA_MOCK=1 ./run.sh` and run the same lines through the page's mock dropdown or
`scripts/demo.py`. The parse → ledger → reply path is identical, only speech is canned.
