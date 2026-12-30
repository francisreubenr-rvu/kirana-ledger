# How the offline parser decides

Payments, names, amounts and stock.

**Payments.** These count as "the customer paid the shop":

| Language | Forms understood |
|---|---|
| Kannada | kottru / kottaru / kotru / koTTru, kottidaare, kottide, kotta, vaapas kotta, ಕೊಟ್ಟರು, ಕೊಟ್ರು, ಕೊಟ್ಟಿದ್ದಾರೆ, ಕೊಟ್ಟಿದೆ, ವಾಪಸ್ ಕೊಟ್ಟ |
| Tamil | kuduthaar / koduthaar, kuduthaanga / koduthaanga, கொடுத்தார், கொடுத்தாங்க, கொடுத்தார்கள், திருப்பி |
| Hindi | jama, wapas, de diye / diye / diya, chukaya, lautaye, दिए / दिया, लौटाए / लौटाया, चुकाए |
| English | paid, returned |

**The "kottru" ambiguity.** *Kottru* (and *diye*, *kuduthaar*) just means "gave". In a kirana it usually means the
customer gave money, but it can also mean the shop gave goods on credit. The rule:

- `<name> <amount> kottru` (bare name) → **payment received** from that customer. This is the default.
- With a credit word (`saala`, `udhaar`, `kadan`) or a dative on the name (`Rameshge`, `Ramesh ge`, `Ramesh ko`,
  `Muruganukku`) → **credit**: the shop gave it to them. `Rameshge 60 saala kottru` = ₹60 udhaar for Ramesh;
  `Fatima ko 2 Maggi diye` = a credit sale.
- Return verbs (`jama`, `wapas`/`ವಾಪಸ್`, `lautaye`) are always a payment.

The spoken confirmation always says which way it went ("Suresh ಅವರಿಂದ 50 ರೂಪಾಯಿ ಬಂದಿದೆ" vs "…ಸಾಲ ಬರೆದಿದೆ"), so a wrong
guess is heard immediately.

**Amounts.** Indian digit grouping is understood (`1,200`, `1,20,000`, `12,34,567`) as well as `1,200,000`; a comma
not inside a number still separates clauses. Replies and WhatsApp summaries use Indian grouping too.

**Names.** STT drift is matched conservatively: first a phonetic key (Sures→Suresh, Laxmi→Lakshmi); then, for
payments and balance queries only, at most 1 typo for 4–7 letter names and 2 for 8+ (Fatma→Fatima). If two
customers are equally close the box does not guess; it asks ("Raesh ಯಾರು? Ramesh ಅಥವಾ Rajesh?") and writes
nothing. Credit entries never use typo matching, so a new *Rajesh* opens his own khata instead of landing on Ramesh's.

**Stock never goes below zero.** If a sale (or a damaged-stock removal) is for more than the ledger holds, the sale
is **still recorded** (the goods have left the counter and the money or udhaar is real), stock is set to 0, and the
reply flags a mismatch: *"स्टॉक में गड़बड़: रिकॉर्ड में Surf Excel 1kg 1 कम थे। स्टॉक 0 लिखा है, कृपया दोबारा गिनती करें।"*
Refusing the sale would have been worse: the owner would have to repeat it after fixing stock, and a skipped credit
sale silently loses udhaar. When stock reaches exactly 0 the reply says the item is finished. No reply, in any
language, speaks a negative number (stock, or a balance in advance, which is read out as "advance").
