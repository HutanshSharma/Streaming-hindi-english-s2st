# Cards, closures, KYC, lockers and pensions.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, digits, num, percent, small


# --------------------------------------------------------------------------
# A credit card bill with charges nobody can explain
# --------------------------------------------------------------------------

def b_card(rng):
    name, g, _ = S.gendered(rng)
    spent = rng.randrange(3, 60) * 1000
    charged = spent + rng.randrange(2, 20) * 1000
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), city=S.pick(rng, E.CITY),
        spent=num(spent), charged=num(charged), extra=num(charged - spent),
        last4=S.numeric_code(rng, 4), d1=d1, d2=d2,
        annual=num(rng.choice([500, 750, 1000, 1500])),
        shop=S.pick(rng, E.SHOP), phone=S.phone(rng),
        days=small(rng.choice([3, 5, 7, 10])),
        cno=S.alpha_code(rng, 2, 6, [2, 3, 3]), **g)


sc_card = Scenario(
    "credit_card_bill", "A credit card bill with charges that do not belong",
    ["banking", "amounts", "digits", "negation", "condition", "self-correction"],
    b_card,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, {bank} के क्रेडिट कार्ड का बिल ग़लत आया है।",
              "{greet}, main {name} {g_bol}, {bank} ke credit card ka bill galat aaya hai.",
              "{greet}, this is {name}; the credit card bill from {bank} has come in wrong."),
            V("{greet}, {name} {g_bol} {city} से, कार्ड के बिल में ज़्यादा पैसे जुड़े हैं।",
              "{greet}, {name} {g_bol} {city} se, card ke bill mein zyaada paise jude hain.",
              "{greet}, this is {name} from {city}; extra money has been added to the card bill."),
            V("कार्ड के आख़िरी चार अंक {last4} हैं, और बिल {charged} का आ गया है।",
              "Card ke aakhiri chaar ank {last4} hain, aur bill {charged} ka aa gaya hai.",
              "The last four digits of the card are {last4}, and the bill has come to {charged}."),
            V("{name} {g_bol}, {d1} वाले स्टेटमेंट पर कुछ पूछना था।",
              "{name} {g_bol}, {d1} waale statement par kuch poochna tha.",
              "This is {name}; I wanted to ask something about the statement of {d1}."),
        ),
        L(
            V("इस महीने मैंने कुल {spent} ख़र्च किए थे, और बिल {charged} का बना है।",
              "Is mahine maine kul {spent} kharch kiye the, aur bill {charged} ka bana hai.",
              "This month I spent {spent} in all, and the bill has been made for {charged}."),
            V("ख़र्चा {charged} का नहीं, सॉरी, {spent} का था, बाक़ी {extra} समझ नहीं आ रहे।",
              "Kharcha {charged} ka nahin, sorry, {spent} ka tha, baaki {extra} samajh nahin aa rahe.",
              "The spending was not {charged} — sorry, it was {spent}; I cannot make sense of the other {extra}."),
        ),
        L(
            V("स्टेटमेंट {d1} का है, और उसमें {extra} अलग से जुड़े हुए हैं।",
              "Statement {d1} ka hai, aur usmein {extra} alag se jude hue hain.",
              "The statement is dated {d1}, and {extra} has been added to it separately."),
            V("{d1} के बिल में एक ट्रांज़ैक्शन {shop} के नाम से है, जो मैंने किया ही नहीं।",
              "{d1} ke bill mein ek transaction {shop} ke naam se hai, jo maine kiya hi nahin.",
              "The bill of {d1} has a transaction in the name of {shop} which I never made."),
        ),
        OPT(
            V("सालाना फ़ीस {annual} भी लगी है, जबकि कार्ड लाइफ़टाइम फ़्री बताया गया था।",
              "Saalaana fees {annual} bhi lagi hai, jabki card lifetime free bataaya gaya tha.",
              "An annual fee of {annual} has also been charged, although the card was said to be lifetime free."),
            V("{annual} की फ़ीस किस बात की है, ये {d1} के बिल में कहीं नहीं लिखा।",
              "{annual} ki fees kis baat ki hai, ye {d1} ke bill mein kahin nahin likha.",
              "What the fee of {annual} is for is written nowhere in the bill of {d1}."),
        ),
        L(
            V("मैंने कार्ड किसी को नहीं दिया, और न ही {d1} के बाद कोई ओटीपी बताया।",
              "Maine card kisi ko nahin diya, aur na hi {d1} ke baad koi OTP bataaya.",
              "I have not given the card to anyone, nor have I shared any OTP since {d1}."),
            V("न मैंने ऑनलाइन कुछ ख़रीदा, न {shop} से {spent} से ऊपर कुछ लिया।",
              "Na maine online kuch khareeda, na {shop} se {spent} se oopar kuch liya.",
              "I bought nothing online, nor did I take anything beyond {spent} from {shop}."),
        ),
        OPT(
            V("{d2} को कस्टमर केयर पर बात की थी, कंप्लेंट नंबर {cno} मिला था।",
              "{d2} ko customer care par baat ki thi, complaint number {cno} mila tha.",
              "I spoke to customer care on {d2} and was given complaint number {cno}."),
            V("शिकायत {cno} पर {d2} से कोई जवाब नहीं आया।",
              "Shikaayat {cno} par {d2} se koi jawaab nahin aaya.",
              "No reply has come on complaint {cno} since {d2}."),
        ),
        OPT(
            V("मैं {spent} आज ही भर {g_dunga}, पर {extra} नहीं {g_dunga}।",
              "Main {spent} aaj hi bhar {g_dunga}, par {extra} nahin {g_dunga}.",
              "I will pay the {spent} today itself, but I will not pay the {extra}."),
            V("कार्ड {last4} पर लिमिट भी घटा दी गई है, वो भी बिना बताए।",
              "Card {last4} par limit bhi ghata di gayi hai, wo bhi bina bataaye.",
              "The limit on card {last4} has also been reduced, and that without telling me."),
        ),
        OPT(
            V("ब्याज और लेट फ़ीस मत लगाइएगा, ग़लती {bank} की तरफ़ से है।",
              "Byaaj aur late fees mat lagaaiyega, galati {bank} ki taraf se hai.",
              "Please do not add interest and late fees; the mistake is on the side of {bank}."),
            V("मेरे पास {d1} से अब तक की सारी रसीदें हैं, {phone} पर भेज {g_sakta}।",
              "Mere paas {d1} se ab tak ki saari raseedein hain, {phone} par bhej {g_sakta}.",
              "I have all the receipts from {d1} onwards; I can send them from {phone}."),
        ),
        L(
            V("अगर {days} दिन में {extra} हटाए नहीं गए, तो मैं लिखित शिकायत {g_karunga}।",
              "Agar {days} din mein {extra} hataaye nahin gaye, to main likhit shikaayat {g_karunga}.",
              "If the {extra} is not removed within {days} days, I will file a written complaint."),
            V("{days} दिन में बिल सुधारकर {spent} कीजिए, वरना मैं कार्ड बंद करवा {g_dunga}।",
              "{days} din mein bill sudhaarkar {spent} kijiye, warna main card band karva {g_dunga}.",
              "Please correct the bill to {spent} within {days} days, otherwise I will have the card closed."),
        ),
        L(
            V("सुधरा हुआ स्टेटमेंट {phone} पर भेज दीजिए, मैं देखकर भर {g_dunga}।",
              "Sudhra hua statement {phone} par bhej dijiye, main dekhkar bhar {g_dunga}.",
              "Please send the corrected statement to {phone}; I will look at it and pay."),
            V("कृपया {cno} पर स्टेटस अपडेट करके {phone} पर बता दीजिए।",
              "Kripya {cno} par status update karke {phone} par bata dijiye.",
              "Please update the status on {cno} and let me know on {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A loan closed in full, with the papers still not returned
# --------------------------------------------------------------------------

def b_foreclose(rng):
    name, g, _ = S.gendered(rng)
    paid = rng.randrange(4, 40) * 100000
    charge = rng.randrange(2, 30) * 1000
    d1, d2 = S.two_dates(rng, 15, 50)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), city=S.pick(rng, E.CITY),
        branch=S.pick(rng, E.LOCALITY), paid=num(paid), charge=num(charge),
        d1=d1, d2=d2, acc=S.numeric_code(rng, 10, [4, 3, 3]),
        weeks=small(rng.randrange(2, 14)), phone=S.phone(rng),
        days=small(rng.choice([7, 10, 15])),
        bm=S.person(rng, "m"), **g)


sc_foreclose = Scenario(
    "loan_closure", "A loan paid off, with the papers still not returned",
    ["banking", "amounts", "digits", "negation", "condition", "self-correction"],
    b_foreclose,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, {bank} से लोन बंद करवाने के बाद काग़ज़ नहीं मिले।",
              "{greet}, main {name} {g_bol}, {bank} se loan band karvaane ke baad kaagaz nahin mile.",
              "{greet}, this is {name}; after closing a loan with {bank} I have not received the papers."),
            V("{greet}, {name} {g_bol} {city} से, {branch} ब्रांच से मेरे ओरिजिनल पेपर आने हैं।",
              "{greet}, {name} {g_bol} {city} se, {branch} branch se mere original paper aane hain.",
              "{greet}, this is {name} from {city}; my original papers are due from the {branch} branch."),
            V("{d1} को मैंने पूरा लोन चुका {g_chuka} हूँ, पर फ़ाइल अब तक बंद नहीं हुई।",
              "{d1} ko maine poora loan chuka {g_chuka} hoon, par file ab tak band nahin hui.",
              "I paid off the whole loan on {d1}, and the file has still not been closed."),
            V("{name} {g_bol}, लोन खाता {acc} को लेकर बात करनी थी।",
              "{name} {g_bol}, loan khaata {acc} ko lekar baat karni thi.",
              "This is {name}; I wanted to talk about loan account {acc}."),
        ),
        L(
            V("लोन खाता नंबर {acc} है, और {d1} को {paid} एक साथ जमा किए थे।",
              "Loan khaata number {acc} hai, aur {d1} ko {paid} ek saath jama kiye the.",
              "The loan account number is {acc}, and on {d1} I deposited {paid} in one go."),
            V("{paid} मैंने {branch} ब्रांच में {d1} को ही भर {g_chuka} हूँ, रसीद भी है।",
              "{paid} maine {branch} branch mein {d1} ko hi bhar {g_chuka} hoon, raseed bhi hai.",
              "I paid the {paid} at the {branch} branch on {d1} itself, and I have the receipt."),
        ),
        L(
            V("तब से {weeks} हफ़्ते हो गए, और न एनओसी मिली न ओरिजिनल काग़ज़।",
              "Tab se {weeks} hafte ho gaye, aur na NOC mili na original kaagaz.",
              "{weeks} weeks have passed since, and I have got neither the NOC nor the original papers."),
            V("{d2} को ब्रांच गया था, वहाँ कहा गया कि फ़ाइल हेड ऑफ़िस में है।",
              "{d2} ko branch gaya tha, wahaan kaha gaya ki file head office mein hai.",
              "I went to the branch on {d2}, and was told the file is at the head office."),
        ),
        OPT(
            V("ऊपर से {charge} का फ़ोरक्लोज़र चार्ज भी लगा दिया गया है।",
              "Oopar se {charge} ka foreclosure charge bhi laga diya gaya hai.",
              "On top of that, a foreclosure charge of {charge} has been levied."),
            V("{charge} का चार्ज किस नियम से लगा, ये {d1} को किसी ने नहीं बताया था।",
              "{charge} ka charge kis niyam se laga, ye {d1} ko kisi ne nahin bataaya tha.",
              "Under which rule the charge of {charge} was levied, nobody told me on {d1}."),
        ),
        L(
            V("मैंने कोई किश्त बाक़ी नहीं रखी, और न ही {d1} के बाद कुछ उधार लिया।",
              "Maine koi kisht baaki nahin rakhi, aur na hi {d1} ke baad kuch udhaar liya.",
              "I have left no instalment unpaid, nor have I borrowed anything since {d1}."),
            V("न खाता {acc} पर कोई डिफ़ॉल्ट है, न कोई नोटिस आया है।",
              "Na khaata {acc} par koi default hai, na koi notice aaya hai.",
              "There is no default on account {acc}, and no notice has come."),
        ),
        OPT(
            V("ब्रांच मैनेजर {bm} ने {d2} को कहा था कि हफ़्ते भर में मिल जाएँगे।",
              "Branch manager {bm} ne {d2} ko kaha tha ki hafte bhar mein mil jaayenge.",
              "The branch manager, {bm}, said on {d2} that I would get them within a week."),
            V("{bm} जी का फ़ोन भी अब नहीं उठता, {d2} से यही हाल है।",
              "{bm} ji ka phone bhi ab nahin uthta, {d2} se yahi haal hai.",
              "{bm} does not answer the phone any more either; it has been like this since {d2}."),
        ),
        OPT(
            V("मकान बेचने की बात चल रही है, काग़ज़ के बिना रजिस्ट्री नहीं होगी।",
              "Makaan bechne ki baat chal rahi hai, kaagaz ke bina registry nahin hogi.",
              "There is talk of selling the house, and without the papers the registry cannot happen."),
            V("सिबिल में भी खाता {acc} अब तक चालू दिख रहा है।",
              "CIBIL mein bhi khaata {acc} ab tak chaalu dikh raha hai.",
              "In the CIBIL record too, account {acc} still shows as running."),
        ),
        OPT(
            V("मुझे {charge} वापस चाहिए और एनओसी भी, दोनों {d2} को माँग {g_chuka} हूँ।",
              "Mujhe {charge} waapas chaahiye aur NOC bhi, dono {d2} ko maang {g_chuka} hoon.",
              "I want the {charge} back and the NOC as well; I asked for both on {d2}."),
            V("काग़ज़ {branch} ब्रांच में ही रखवा दीजिए, मैं ख़ुद ले {g_jaunga}।",
              "Kaagaz {branch} branch mein hi rakhva dijiye, main khud le {g_jaunga}.",
              "Please have the papers kept at the {branch} branch and I will collect them myself."),
        ),
        L(
            V("अगर {days} दिन में {acc} के काग़ज़ नहीं मिले, तो मैं ओम्बड्समैन को लिख {g_dunga}।",
              "Agar {days} din mein {acc} ke kaagaz nahin mile, to main ombudsman ko likh {g_dunga}.",
              "If I do not get the papers for {acc} within {days} days, I will write to the ombudsman."),
            V("{days} दिन में {acc} की एनओसी निकालिए, वरना मुझे उपभोक्ता फ़ोरम जाना पड़ेगा।",
              "{days} din mein {acc} ki NOC nikaaliye, warna mujhe upbhokta forum jaana padega.",
              "Please issue the NOC for {acc} within {days} days, otherwise I will have to go to the consumer forum."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि काग़ज़ कब तक तैयार होंगे।",
              "Kripya {phone} par bata dijiye ki kaagaz kab tak taiyaar honge.",
              "Please tell me on {phone} by when the papers will be ready."),
            V("खाता {acc} बंद करके कन्फ़र्मेशन {phone} पर भेज दीजिए।",
              "Khaata {acc} band karke confirmation {phone} par bhej dijiye.",
              "Please close account {acc} and send the confirmation to {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# An account frozen for want of KYC
# --------------------------------------------------------------------------

def b_kyc(rng):
    name, g, _ = S.gendered(rng)
    bal = rng.randrange(5, 200) * 1000
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), branch=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY), bal=num(bal), d1=d1, d2=d2,
        acc=S.numeric_code(rng, 9, [3, 3, 3]), phone=S.phone(rng),
        days=small(rng.choice([2, 3, 5, 7])),
        father=S.person(rng, "m"), emi=num(rng.randrange(3, 25) * 1000),
        weeks=small(rng.randrange(2, 10)), **g)


sc_kyc = Scenario(
    "kyc_freeze", "An account frozen although the KYC papers were given",
    ["banking", "documents", "digits", "negation", "condition", "self-correction"],
    b_kyc,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, मेरा खाता केवाईसी के नाम पर रोक दिया गया है।",
              "{greet}, main {name} {g_bol}, mera khaata KYC ke naam par rok diya gaya hai.",
              "{greet}, this is {name}; my account has been frozen in the name of KYC."),
            V("{greet}, {name} {g_bol} {city} से, {bank} में मेरा खाता चालू नहीं हो रहा।",
              "{greet}, {name} {g_bol} {city} se, {bank} mein mera khaata chaalu nahin ho raha.",
              "{greet}, this is {name} from {city}; my account at {bank} is not working."),
            V("{d1} से खाता {acc} फ़्रीज़ पड़ा है, और उसमें {bal} जमा हैं।",
              "{d1} se khaata {acc} freeze pada hai, aur usmein {bal} jama hain.",
              "Since {d1} account {acc} has been frozen, with {bal} lying in it."),
            V("{name} {g_bol}, {branch} ब्रांच में केवाईसी के काग़ज़ दे {g_chuka} हूँ।",
              "{name} {g_bol}, {branch} branch mein KYC ke kaagaz de {g_chuka} hoon.",
              "This is {name}; I have already given the KYC papers at the {branch} branch."),
        ),
        L(
            V("खाता नंबर {acc} है, और {bank} की {branch} ब्रांच का है।",
              "Khaata number {acc} hai, aur {bank} ki {branch} branch ka hai.",
              "The account number is {acc}, at the {branch} branch of {bank}."),
            V("{acc} वाले खाते में {bal} पड़े हैं, और निकाल नहीं पा {g_raha} हूँ।",
              "{acc} waale khaate mein {bal} pade hain, aur nikaal nahin pa {g_raha} hoon.",
              "There is {bal} lying in account {acc}, and I cannot withdraw it."),
        ),
        L(
            V("मैंने {d1} को आधार, पैन और फ़ोटो तीनों जमा कर दिए थे।",
              "Maine {d1} ko aadhaar, PAN aur photo teenon jama kar diye the.",
              "On {d1} I submitted all three — the Aadhaar, the PAN and the photograph."),
            V("काग़ज़ {d2} को नहीं, सॉरी, {d1} को ही जमा किए थे, रसीद भी ली थी।",
              "Kaagaz {d2} ko nahin, sorry, {d1} ko hi jama kiye the, raseed bhi li thi.",
              "The papers were not submitted on {d2} — sorry, it was on {d1}, and I took a receipt."),
        ),
        OPT(
            V("फिर भी {d2} को मैसेज आया कि केवाईसी अधूरी है।",
              "Phir bhi {d2} ko message aaya ki KYC adhoori hai.",
              "Even so, a message came on {d2} saying the KYC is incomplete."),
            V("{weeks} हफ़्ते से यही चल रहा है, हर बार नया काग़ज़ माँगा जाता है।",
              "{weeks} hafte se yahi chal raha hai, har baar naya kaagaz maanga jaata hai.",
              "This has been going on for {weeks} weeks, with a new paper asked for each time."),
        ),
        L(
            V("मैंने न पता बदला, न नाम, सब कुछ {father} जी के रिकॉर्ड जैसा ही है।",
              "Maine na pata badla, na naam, sab kuch {father} ji ke record jaisa hi hai.",
              "I have changed neither my address nor my name; everything matches the record of {father}."),
            V("न मेरा कोई दूसरा खाता है, न {acc} पर कोई शिकायत दर्ज है।",
              "Na mera koi doosra khaata hai, na {acc} par koi shikaayat darj hai.",
              "I have no other account, and no complaint is registered against {acc}."),
        ),
        OPT(
            V("हर महीने {emi} की किश्त इसी खाते से जाती है, वो भी रुक गई।",
              "Har mahine {emi} ki kisht isi khaate se jaati hai, wo bhi ruk gayi.",
              "An instalment of {emi} goes from this account every month, and that has stopped too."),
            V("{emi} बाउंस होने का चार्ज भी मुझ पर ही लग गया।",
              "{emi} bounce hone ka charge bhi mujh par hi lag gaya.",
              "The charge for the {emi} bouncing has been put on me as well."),
        ),
        OPT(
            V("घर का ख़र्च इसी {bal} पर चल रहा था, अब बहुत दिक़्क़त है।",
              "Ghar ka kharch isi {bal} par chal raha tha, ab bahut dikkat hai.",
              "The household was running on that {bal}, and now there is great difficulty."),
            V("अगर कोई काग़ज़ और चाहिए तो {phone} पर बता दीजिए, मैं आज ही दे {g_dunga}।",
              "Agar koi kaagaz aur chaahiye to {phone} par bata dijiye, main aaj hi de {g_dunga}.",
              "If any other paper is needed, tell me on {phone} and I will give it today itself."),
        ),
        OPT(
            V("{branch} ब्रांच में तीन बार जा {g_chuka} हूँ, हर बार लौटा दिया जाता है।",
              "{branch} branch mein teen baar ja {g_chuka} hoon, har baar lauta diya jaata hai.",
              "I have been to the {branch} branch three times, and each time I am sent back."),
            V("मुझे {d1} वाली रसीद का नंबर भी याद है, चाहें तो मिला लीजिए।",
              "Mujhe {d1} waali raseed ka number bhi yaad hai, chaahein to mila lijiye.",
              "I even remember the number of the receipt from {d1}; check it if you like."),
        ),
        L(
            V("अगर {days} दिन में खाता चालू नहीं हुआ, तो मैं शिकायत दर्ज {g_karunga}।",
              "Agar {days} din mein khaata chaalu nahin hua, to main shikaayat darj {g_karunga}.",
              "If the account is not unfrozen within {days} days, I will register a complaint."),
            V("{days} दिन में {acc} खोल दीजिए, वरना मुझे ऊपर लिखना पड़ेगा।",
              "{days} din mein {acc} khol dijiye, warna mujhe oopar likhna padega.",
              "Please unfreeze {acc} within {days} days, otherwise I will have to write to the higher office."),
        ),
        L(
            V("कन्फ़र्मेशन {phone} पर भेज दीजिए, यही नंबर खाते में दर्ज है।",
              "Confirmation {phone} par bhej dijiye, yahi number khaate mein darj hai.",
              "Please send the confirmation to {phone}; that is the number on the account."),
            V("कृपया {phone} पर बता दीजिए कि {bal} कब तक निकाल {g_paunga}।",
              "Kripya {phone} par bata dijiye ki {bal} kab tak nikaal {g_paunga}.",
              "Please tell me on {phone} by when I will be able to withdraw the {bal}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# Locker rent charged for a locker never allotted
# --------------------------------------------------------------------------

def b_locker(rng):
    name, g, _ = S.gendered(rng)
    rent = rng.randrange(10, 60) * 100
    d1, d2 = S.two_dates(rng, 20, 60)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), branch=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY), rent=num(rent),
        years=small(rng.choice([2, 3, 4, 5])), d1=d1, d2=d2,
        acc=S.numeric_code(rng, 9, [3, 3, 3]),
        locker=S.numeric_code(rng, 3), phone=S.phone(rng),
        days=small(rng.choice([5, 7, 10])),
        bm=S.person(rng), total=num(rent * rng.choice([2, 3])), **g)


sc_locker = Scenario(
    "locker_rent", "Locker rent taken for a locker never given",
    ["banking", "amounts", "dates", "negation", "condition", "self-correction"],
    b_locker,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, लॉकर का किराया कट रहा है पर लॉकर मिला ही नहीं।",
              "{greet}, main {name} {g_bol}, locker ka kiraaya kat raha hai par locker mila hi nahin.",
              "{greet}, this is {name}; locker rent is being deducted but I was never given a locker."),
            V("{greet}, {name} {g_bol} {city} से, {bank} की {branch} ब्रांच से बात करनी थी।",
              "{greet}, {name} {g_bol} {city} se, {bank} ki {branch} branch se baat karni thi.",
              "{greet}, this is {name} from {city}; I wanted to speak to the {branch} branch of {bank}."),
            V("खाते {acc} से हर साल {rent} लॉकर के नाम पर कट जाते हैं।",
              "Khaate {acc} se har saal {rent} locker ke naam par kat jaate hain.",
              "Every year {rent} is deducted from account {acc} in the name of a locker."),
            V("{name} {g_bol}, {d1} को लॉकर के लिए फ़ॉर्म भरा था, आगे कुछ नहीं हुआ।",
              "{name} {g_bol}, {d1} ko locker ke liye form bhara tha, aage kuch nahin hua.",
              "This is {name}; I filled in a locker form on {d1}, and nothing happened after that."),
        ),
        L(
            V("मैंने {d1} को लॉकर के लिए आवेदन किया था, नंबर {locker} भी बताया गया था।",
              "Maine {d1} ko locker ke liye aavedan kiya tha, number {locker} bhi bataaya gaya tha.",
              "I applied for a locker on {d1}, and was even told the number would be {locker}."),
            V("लॉकर {locker} मेरे नाम पर दिखाया जाता है, पर चाबी कभी नहीं मिली।",
              "Locker {locker} mere naam par dikhaaya jaata hai, par chaabi kabhi nahin mili.",
              "Locker {locker} is shown in my name, but I have never been given a key."),
        ),
        L(
            V("फिर भी {years} साल से हर साल {rent} खाते से काटे जा रहे हैं।",
              "Phir bhi {years} saal se har saal {rent} khaate se kaate ja rahe hain.",
              "Even so, {rent} has been deducted from the account every year for {years} years."),
            V("कुल मिलाकर {total} कट चुके हैं, और लॉकर एक दिन भी इस्तेमाल नहीं {g_karta}।",
              "Kul milaakar {total} kat chuke hain, aur locker ek din bhi istemaal nahin {g_karta}.",
              "Altogether {total} has been taken, and I have not used the locker for a single day."),
        ),
        OPT(
            V("{d2} को ब्रांच में पूछा था, कहा गया कि वेटिंग लिस्ट में नाम है।",
              "{d2} ko branch mein poocha tha, kaha gaya ki waiting list mein naam hai.",
              "I asked at the branch on {d2}, and was told my name is on a waiting list."),
            V("अगर वेटिंग में हूँ तो {rent} किस बात का, ये कोई नहीं बताता।",
              "Agar waiting mein hoon to {rent} kis baat ka, ye koi nahin bataata.",
              "If I am on a waiting list, then what the {rent} is for nobody will say."),
        ),
        L(
            V("मैंने न कभी लॉकर खोला, न {d1} के बाद कोई चाबी ली।",
              "Maine na kabhi locker khola, na {d1} ke baad koi chaabi li.",
              "I have never opened a locker, nor taken any key since {d1}."),
            V("न मेरे नाम कोई दूसरा लॉकर है, न {acc} पर कोई और चार्ज बनता है।",
              "Na mere naam koi doosra locker hai, na {acc} par koi aur charge banta hai.",
              "I have no other locker in my name, and no other charge is due on {acc}."),
        ),
        OPT(
            V("ब्रांच मैनेजर {bm} से {d2} को मिला था, उन्होंने देखने को कहा था।",
              "Branch manager {bm} se {d2} ko mila tha, unhone dekhne ko kaha tha.",
              "I met the branch manager, {bm}, on {d2}, and was told it would be looked into."),
            V("{bm} जी ने {d2} को कहा था कि अगली बार से नहीं कटेगा, पर कटता रहा।",
              "{bm} ji ne {d2} ko kaha tha ki agli baar se nahin katega, par katta raha.",
              "{bm} said on {d2} that it would not be deducted again, and it kept being deducted."),
        ),
        OPT(
            V("या तो लॉकर {locker} दे दीजिए, या {total} वापस कर दीजिए।",
              "Ya to locker {locker} de dijiye, ya {total} waapas kar dijiye.",
              "Either give me locker {locker}, or return the {total}."),
            V("मुझे {years} साल का पूरा हिसाब चाहिए, कब-कब {rent} कटा।",
              "Mujhe {years} saal ka poora hisaab chaahiye, kab-kab {rent} kata.",
              "I want a full account for {years} years, showing when the {rent} was taken each time."),
        ),
        OPT(
            V("घर के ज़ेवर अब भी घर में ही रखे हैं, इसी वजह से डर लगता है।",
              "Ghar ke zewar ab bhi ghar mein hi rakhe hain, isi wajah se dar lagta hai.",
              "The family jewellery is still kept at home, which is why I worry."),
            V("{branch} ब्रांच में जगह न हो तो दूसरी ब्रांच में दिलवा दीजिए।",
              "{branch} branch mein jagah na ho to doosri branch mein dilva dijiye.",
              "If there is no space at the {branch} branch, please get me one at another branch."),
        ),
        L(
            V("अगर {days} दिन में फ़ैसला नहीं हुआ, तो मैं लिखित शिकायत {g_dunga}।",
              "Agar {days} din mein faisla nahin hua, to main likhit shikaayat {g_dunga}.",
              "If no decision is made within {days} days, I will give a written complaint."),
            V("{days} दिन में {total} वापस कीजिए, वरना मुझे आगे जाना पड़ेगा।",
              "{days} din mein {total} waapas kijiye, warna mujhe aage jaana padega.",
              "Please refund the {total} within {days} days, otherwise I will have to take it further."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि लॉकर कब तक मिलेगा।",
              "Kripya {phone} par bata dijiye ki locker kab tak milega.",
              "Please tell me on {phone} by when I will get a locker."),
            V("खाते {acc} से आगे {rent} मत काटिएगा, ये पक्का कर लीजिए।",
              "Khaate {acc} se aage {rent} mat kaatiyega, ye pakka kar lijiye.",
              "Please do not deduct {rent} from account {acc} again; make sure of that."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A demand draft that never reached
# --------------------------------------------------------------------------

def b_dd(rng):
    name, g, _ = S.gendered(rng)
    amt = rng.randrange(10, 300) * 1000
    fee = rng.choice([50, 75, 100, 150])
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), branch=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY), amt=num(amt), fee=num(fee),
        dd=S.numeric_code(rng, 6, [3, 3]), d1=d1, d2=d2,
        school=S.pick(rng, E.SCHOOL), phone=S.phone(rng),
        days=small(rng.choice([2, 3, 5, 7])),
        acc=S.numeric_code(rng, 9, [3, 3, 3]), **g)


sc_dd = Scenario(
    "demand_draft", "A demand draft that never reached the other side",
    ["banking", "amounts", "digits", "negation", "condition", "self-correction"],
    b_dd,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, {bank} से बनवाया डीडी अब तक नहीं पहुँचा।",
              "{greet}, main {name} {g_bol}, {bank} se banvaaya DD ab tak nahin pahuncha.",
              "{greet}, this is {name}; a demand draft made at {bank} has still not reached."),
            V("{greet}, {name} {g_bol} {city} से, एक डिमांड ड्राफ़्ट को लेकर दिक़्क़त है।",
              "{greet}, {name} {g_bol} {city} se, ek demand draft ko lekar dikkat hai.",
              "{greet}, this is {name} from {city}; there is a problem with a demand draft."),
            V("डीडी नंबर {dd} है, और {amt} का {d1} को बनवाया था।",
              "DD number {dd} hai, aur {amt} ka {d1} ko banvaaya tha.",
              "The DD number is {dd}, made for {amt} on {d1}."),
            V("{name} {g_bol}, {school} की फ़ीस का डीडी बीच में ही अटक गया है।",
              "{name} {g_bol}, {school} ki fees ka DD beech mein hi atak gaya hai.",
              "This is {name}; the draft for the fees at {school} has got stuck midway."),
        ),
        L(
            V("{d1} को {branch} ब्रांच से {amt} का डीडी बनवाया था, नंबर {dd}।",
              "{d1} ko {branch} branch se {amt} ka DD banvaaya tha, number {dd}.",
              "On {d1} I had a draft for {amt} made at the {branch} branch, number {dd}."),
            V("रक़म {fee} की नहीं, सॉरी, डीडी {amt} का था और कमीशन {fee} लिया गया।",
              "Raqam {fee} ki nahin, sorry, DD {amt} ka tha aur commission {fee} liya gaya.",
              "The amount was not {fee} — sorry, the draft was for {amt}, and {fee} was taken as commission."),
        ),
        L(
            V("डीडी {school} के नाम का था, और {d2} तक वहाँ जमा होना था।",
              "DD {school} ke naam ka tha, aur {d2} tak wahaan jama hona tha.",
              "The draft was in the name of {school}, and had to be deposited there by {d2}."),
            V("{school} वाले कहते हैं कि उन्हें {dd} कभी मिला ही नहीं।",
              "{school} waale kehte hain ki unhein {dd} kabhi mila hi nahin.",
              "{school} says that they never received {dd} at all."),
        ),
        OPT(
            V("पैसा मेरे खाते {acc} से {d1} को ही कट गया था।",
              "Paisa mere khaate {acc} se {d1} ko hi kat gaya tha.",
              "The money was debited from my account {acc} on {d1} itself."),
            V("स्टेटमेंट में {amt} और {fee} दोनों की एंट्री साफ़ दिख रही है।",
              "Statement mein {amt} aur {fee} dono ki entry saaf dikh rahi hai.",
              "Both the {amt} and the {fee} show clearly as entries in the statement."),
        ),
        L(
            V("मैंने डीडी कैंसल नहीं करवाया, और न ही {d1} के बाद कोई दूसरा बनवाया।",
              "Maine DD cancel nahin karvaaya, aur na hi {d1} ke baad koi doosra banvaaya.",
              "I did not have the draft cancelled, nor did I have another made after {d1}."),
            V("न मैंने {dd} किसी और को दिया, न वो मेरे पास से कहीं गया।",
              "Na maine {dd} kisi aur ko diya, na wo mere paas se kahin gaya.",
              "I did not give {dd} to anyone else, nor did it go anywhere from my hands."),
        ),
        OPT(
            V("{d2} को ब्रांच गया था, वहाँ कहा गया कि डाक से भेजा जा चुका है।",
              "{d2} ko branch gaya tha, wahaan kaha gaya ki daak se bheja ja chuka hai.",
              "I went to the branch on {d2}, and was told it had already been sent by post."),
            V("डाक की रसीद भी नहीं दिखाई गई, सिर्फ़ {d2} की तारीख़ बताई गई।",
              "Daak ki raseed bhi nahin dikhaayi gayi, sirf {d2} ki taareekh bataayi gayi.",
              "No postal receipt was shown either; only the date {d2} was mentioned."),
        ),
        OPT(
            V("{school} की फ़ीस की आख़िरी तारीख़ निकल रही है, इसलिए जल्दी है।",
              "{school} ki fees ki aakhiri taareekh nikal rahi hai, isliye jaldi hai.",
              "The last date for the fees at {school} is running out, which is why it is urgent."),
            V("या तो {dd} ढूँढ़िए, या डुप्लिकेट बनवाकर दीजिए, {fee} मैं दोबारा नहीं {g_dunga}।",
              "Ya to {dd} dhoondhiye, ya duplicate banvaakar dijiye, {fee} main dobaara nahin {g_dunga}.",
              "Either find {dd} or have a duplicate made; I will not pay the {fee} a second time."),
        ),
        OPT(
            V("डुप्लिकेट के लिए जो भी काग़ज़ चाहिए, मैं {phone} पर भेज {g_dunga}।",
              "Duplicate ke liye jo bhi kaagaz chaahiye, main {phone} par bhej {g_dunga}.",
              "Whatever papers are needed for a duplicate, I will send them from {phone}."),
            V("इस चक्कर में {school} में सीट भी जा सकती है, ये समझिए।",
              "Is chakkar mein {school} mein seat bhi ja sakti hai, ye samajhiye.",
              "Because of all this the seat at {school} could be lost too; please understand that."),
        ),
        L(
            V("अगर {days} दिन में हल नहीं निकला, तो मैं {amt} की लिखित माँग {g_karunga}।",
              "Agar {days} din mein hal nahin nikla, to main {amt} ki likhit maang {g_karunga}.",
              "If this is not resolved within {days} days, I will claim the {amt} in writing."),
            V("{days} दिन में डुप्लिकेट डीडी दीजिए, वरना मुझे शिकायत करनी पड़ेगी।",
              "{days} din mein duplicate DD dijiye, warna mujhe shikaayat karni padegi.",
              "Please give me a duplicate draft within {days} days, otherwise I will have to complain."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {dd} का क्या हुआ।",
              "Kripya {phone} par bata dijiye ki {dd} ka kya hua.",
              "Please tell me on {phone} what has happened to {dd}."),
            V("मुझे {branch} ब्रांच से ही जवाब चाहिए, {phone} पर कॉल करवा दीजिए।",
              "Mujhe {branch} branch se hi jawaab chaahiye, {phone} par call karva dijiye.",
              "I want the answer from the {branch} branch itself; please have someone call {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A pension that has stopped coming
# --------------------------------------------------------------------------

def b_pension(rng):
    name, g, _ = S.gendered(rng)
    pension = rng.randrange(6, 35) * 1000
    d1, d2 = S.two_dates(rng, 20, 60)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), branch=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY), pension=num(pension),
        months=small(rng.randrange(2, 8)),
        total=num(pension * rng.randrange(2, 6)), d1=d1, d2=d2,
        ppo=S.alpha_code(rng, 2, 7, [2, 3, 4]),
        acc=S.numeric_code(rng, 9, [3, 3, 3]), phone=S.phone(rng),
        age=small(rng.randrange(62, 86)),
        days=small(rng.choice([5, 7, 10])), **g)


sc_pension = Scenario(
    "pension_credit", "A pension that has stopped being credited",
    ["banking", "amounts", "digits", "negation", "condition", "self-correction"],
    b_pension,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, मेरी पेंशन {months} महीने से नहीं आ रही।",
              "{greet}, main {name} {g_bol}, meri pension {months} mahine se nahin aa rahi.",
              "{greet}, this is {name}; my pension has not come for {months} months."),
            V("{greet}, {name} {g_bol} {city} से, {bank} में पेंशन खाता है मेरा।",
              "{greet}, {name} {g_bol} {city} se, {bank} mein pension khaata hai mera.",
              "{greet}, this is {name} from {city}; my pension account is with {bank}."),
            V("पीपीओ नंबर {ppo} है, और हर महीने {pension} आने चाहिए।",
              "PPO number {ppo} hai, aur har mahine {pension} aane chaahiye.",
              "The PPO number is {ppo}, and {pension} should come every month."),
            V("{name} {g_bol}, उम्र {age} साल है, और पेंशन {d1} से रुकी हुई है।",
              "{name} {g_bol}, umar {age} saal hai, aur pension {d1} se ruki hui hai.",
              "This is {name}; I am {age}, and the pension has been held up since {d1}."),
        ),
        L(
            V("पेंशन खाता {acc} है, {bank} की {branch} ब्रांच में।",
              "Pension khaata {acc} hai, {bank} ki {branch} branch mein.",
              "The pension account is {acc}, at the {branch} branch of {bank}."),
            V("{acc} में हर महीने की पहली तारीख़ को {pension} आता था।",
              "{acc} mein har mahine ki pehli taareekh ko {pension} aata tha.",
              "{pension} used to come into {acc} on the first of every month."),
        ),
        L(
            V("{d1} के बाद एक बार भी पैसा नहीं आया, {months} महीने हो गए।",
              "{d1} ke baad ek baar bhi paisa nahin aaya, {months} mahine ho gaye.",
              "Not once has the money come since {d1}; {months} months have passed."),
            V("कुल {total} बाक़ी बनता है, {pension} के हिसाब से।",
              "Kul {total} baaki banta hai, {pension} ke hisaab se.",
              "Altogether {total} is due, going by {pension} a month."),
        ),
        OPT(
            V("मैंने {d2} को जीवन प्रमाण पत्र भी जमा कर दिया था।",
              "Maine {d2} ko jeevan pramaan patra bhi jama kar diya tha.",
              "I submitted the life certificate on {d2} as well."),
            V("सर्टिफ़िकेट {d1} को नहीं, सॉरी, {d2} को जमा किया था, रसीद मेरे पास है।",
              "Certificate {d1} ko nahin, sorry, {d2} ko jama kiya tha, raseed mere paas hai.",
              "The certificate was submitted not on {d1} — sorry, on {d2} — and I have the receipt."),
        ),
        L(
            V("मैंने न खाता बदला, न {acc} बंद करवाया, सब वैसा ही है।",
              "Maine na khaata badla, na {acc} band karvaaya, sab waisa hi hai.",
              "I have neither changed the account nor closed {acc}; everything is as it was."),
            V("न मेरा पता बदला है, न {ppo} में कोई सुधार करवाया है।",
              "Na mera pata badla hai, na {ppo} mein koi sudhaar karvaaya hai.",
              "My address has not changed, and I have had no correction made to {ppo}."),
        ),
        OPT(
            V("{branch} ब्रांच में दो बार जा {g_chuka} हूँ, कहते हैं ट्रेज़री से नहीं आया।",
              "{branch} branch mein do baar ja {g_chuka} hoon, kehte hain treasury se nahin aaya.",
              "I have been to the {branch} branch twice; they say it has not come from the treasury."),
            V("ट्रेज़री वाले {bank} पर डाल देते हैं, और {bank} ट्रेज़री पर।",
              "Treasury waale {bank} par daal dete hain, aur {bank} treasury par.",
              "The treasury puts it on {bank}, and {bank} puts it on the treasury."),
        ),
        OPT(
            V("इसी {pension} से दवाई और राशन चलता है, अब उधार लेना पड़ रहा है।",
              "Isi {pension} se dawaai aur raashan chalta hai, ab udhaar lena pad raha hai.",
              "The medicines and rations run on that {pension}; now I am having to borrow."),
            V("इस उम्र में {branch} तक बार-बार आना मुश्किल है, {age} साल का हो {g_chuka} हूँ।",
              "Is umar mein {branch} tak baar-baar aana mushkil hai, {age} saal ka ho {g_chuka} hoon.",
              "At this age it is hard to keep coming to {branch}; I am {age} now."),
        ),
        OPT(
            V("अगर कोई फ़ॉर्म बाक़ी है तो {phone} पर बता दीजिए, बेटा भर देगा।",
              "Agar koi form baaki hai to {phone} par bata dijiye, beta bhar dega.",
              "If any form is pending, tell me on {phone} and my son will fill it in."),
            V("पिछले {months} महीने का बकाया एक साथ आ जाए तो अच्छा रहेगा।",
              "Pichhle {months} mahine ka bakaaya ek saath aa jaaye to achcha rahega.",
              "It would be good if the arrears of the last {months} months came together."),
        ),
        L(
            V("अगर {days} दिन में {total} नहीं आया, तो मैं कोषागार में शिकायत {g_karunga}।",
              "Agar {days} din mein {total} nahin aaya, to main koshaagaar mein shikaayat {g_karunga}.",
              "If the {total} does not come within {days} days, I will complain to the treasury office."),
            V("{days} दिन में पेंशन चालू कीजिए, वरना मुझे अफ़सर से मिलना पड़ेगा।",
              "{days} din mein pension chaalu kijiye, warna mujhe afsar se milna padega.",
              "Please restart the pension within {days} days, otherwise I will have to meet the officer."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ppo} पर क्या अटका है।",
              "Kripya {phone} par bata dijiye ki {ppo} par kya atka hai.",
              "Please tell me on {phone} what is stuck on {ppo}."),
            V("खाते {acc} में पैसा आते ही मुझे {phone} पर मैसेज कर दीजिए।",
              "Khaate {acc} mein paisa aate hi mujhe {phone} par message kar dijiye.",
              "As soon as the money comes into account {acc}, please message me on {phone}."),
        ),
    ],
)


SCENARIOS = [sc_card, sc_foreclose, sc_kyc, sc_locker, sc_dd, sc_pension]
