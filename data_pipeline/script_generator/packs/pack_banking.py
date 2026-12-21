# Banking and lending calls.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import T, decimal, digits, half, num, percent, small


# --------------------------------------------------------------------------
# 1. An account was closed, and then money left it anyway
# --------------------------------------------------------------------------

def b_bank_close(rng):
    name, g, _ = S.gendered(rng)
    right = "".join(str(rng.randrange(10)) for _ in range(4))
    second = str((int(right[1]) + rng.choice([1, 2, 7, 8])) % 10)
    amt, _n = S.money(rng, 1200, 9800, 100)
    d1 = S.a_date(rng)
    slots = {
        "name": name, "bank": S.pick(rng, E.BANK),
        "branch": S.pick(rng, E.LOCALITY), "city": S.pick(rng, E.CITY),
        "d1": d1, "amt": amt,
        "w4": digits(right[0] + second), "r4": digits(right),
        "phone": S.phone(rng), "days": small(rng.choice([5, 7, 10, 15])),
        "bm": S.person(rng, "m"),
    }
    slots.update(g)
    return slots


sc_bank_close = Scenario(
    "bank_close", "A closed account is still being debited",
    ["banking", "self-correction", "negation", "condition", "digits"],
    b_bank_close,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, {bank} की {branch} ब्रांच में मेरा अकाउंट है।",
              "{greet}, main {name} {g_bol}, {bank} ki {branch} branch mein mera account hai.",
              "{greet}, this is {name}; I have an account at the {branch} branch of {bank}."),
            V("{greet}, मेरा नाम {name} है, मैं {bank} की {branch} ब्रांच का कस्टमर हूँ।",
              "{greet}, mera naam {name} hai, main {bank} ki {branch} branch ka customer hoon.",
              "{greet}, my name is {name} and I am a customer of the {branch} branch of {bank}."),
            V("जी नमस्ते, {name} {g_bol} {city} से, {bank} में मेरा खाता है।",
              "Ji namaste, {name} {g_bol} {city} se, {bank} mein mera khaata hai.",
              "Hello, this is {name} from {city}; I hold an account with {bank}."),
        ),
        L(
            V("{d1} को मैंने अपना पुराना सेविंग्स अकाउंट ब्रांच जाकर बंद करवा दिया था।",
              "{d1} ko maine apna purana savings account branch jaakar band karva diya tha.",
              "On {d1} I went to the branch and had my old savings account closed."),
            V("{d1} को मैंने वो खाता बंद करवाया था और क्लोज़र फ़ॉर्म भी जमा कर दिया था।",
              "{d1} ko maine wo khaata band karvaaya tha aur closure form bhi jama kar diya tha.",
              "I had that account closed on {d1}, and I submitted the closure form as well."),
        ),
        L(
            V("लेकिन आज सुबह मेरे फ़ोन पर मैसेज आया कि उसी अकाउंट से {amt} रुपये कट गए हैं।",
              "Lekin aaj subah mere phone par message aaya ki usi account se {amt} rupaye kat gaye hain.",
              "But this morning I got a message on my phone saying {amt} rupees have been deducted from that same account."),
            V("आज सुबह अचानक मैसेज आया कि बंद खाते से {amt} रुपये डेबिट हो गए हैं।",
              "Aaj subah achaanak message aaya ki band khaate se {amt} rupaye debit ho gaye hain.",
              "This morning a message suddenly arrived saying {amt} rupees had been debited from the closed account."),
        ),
        L(
            V("अकाउंट नंबर के आख़िरी चार अंक हैं {w4}, नहीं नहीं, {r4}।",
              "Account number ke aakhiri chaar ank hain {w4}, nahin nahin, {r4}.",
              "The last four digits of the account number are {w4} — no, no, {r4}."),
            V("खाता नंबर के आख़िरी अंक {w4} हैं, सॉरी, {r4} हैं।",
              "Khaata number ke aakhiri ank {w4} hain, sorry, {r4} hain.",
              "The last digits of the account number are {w4} — sorry, {r4}."),
        ),
        OPT(
            V("मैंने उस खाते से कोई ट्रांज़ैक्शन नहीं किया, और डेबिट कार्ड भी {d1} को ब्रांच में जमा कर दिया था।",
              "Maine us khaate se koi transaction nahin kiya, aur debit card bhi {d1} ko branch mein jama kar diya tha.",
              "I did not make any transaction from that account, and I handed in the debit card at the branch on {d1} itself."),
            V("न मैंने कोई पेमेंट किया था, न कोई ऑटो डेबिट चालू था, कार्ड भी {bank} की ब्रांच में जमा हो चुका था।",
              "Na maine koi payment kiya tha, na koi auto debit chaalu tha, card bhi {bank} ki branch mein jama ho chuka tha.",
              "I made no payment and no auto-debit was active; the card had already been handed in at the {bank} branch."),
        ),
        L(
            V("अगर {amt} रुपये {days} दिन में वापस नहीं आए, तो मैं बैंकिंग ओम्बड्समैन को कंप्लेंट {g_karunga}।",
              "Agar {amt} rupaye {days} din mein waapas nahin aaye, to main banking ombudsman ko complaint {g_karunga}.",
              "If the {amt} rupees is not returned within {days} days, I will complain to the banking ombudsman."),
            V("अगर {days} दिन के अंदर {amt} का रिवर्सल नहीं हुआ, तो मुझे {bank} के नोडल ऑफ़िसर को लिखना पड़ेगा।",
              "Agar {days} din ke andar {amt} ka reversal nahin hua, to mujhe {bank} ke nodal officer ko likhna padega.",
              "If the {amt} is not reversed within {days} days, I will have to write to the nodal officer of {bank}."),
        ),
        OPT(
            V("मेरा रजिस्टर्ड मोबाइल नंबर पुराना है, तो कोई भी ओटीपी इस नए नंबर पर भेजिएगा, {phone}।",
              "Mera registered mobile number purana hai, to koi bhi OTP is naye number par bhejiyega, {phone}.",
              "My registered mobile number is the old one, so please send any OTP to this new number, {phone}."),
            V("आगे से मुझे {phone} इस नंबर पर ही कॉल कीजिएगा, पुराना नंबर अब बंद है।",
              "Aage se mujhe {phone} is number par hi call kijiyega, purana number ab band hai.",
              "From now on please call me only on this number, {phone}; the old number is closed."),
        ),
        OPT(
            V("ब्रांच मैनेजर {bm} ने कहा था कि क्लोज़र कन्फ़र्मेशन आ जाएगा, पर वो भी नहीं आया।",
              "Branch manager {bm} ne kaha tha ki closure confirmation aa jaayega, par wo bhi nahin aaya.",
              "The branch manager, {bm}, had said the closure confirmation would come, but that never arrived either."),
            V("मेरे पास {d1} की क्लोज़र रसीद है, कहिए तो व्हाट्सएप पर अभी भेज {g_dunga}।",
              "Mere paas {d1} ki closure raseed hai, kahiye to WhatsApp par abhi bhej {g_dunga}.",
              "I have the closure receipt from {d1}; if you like, I can send it on WhatsApp right now."),
        ),
        OPT(
            V("और हाँ, इस खाते पर कोई लोन या लॉकर नहीं था, सिर्फ़ सेविंग्स था, {bm} जी ने ख़ुद चेक किया था।",
              "Aur haan, is khaate par koi loan ya locker nahin tha, sirf savings tha, {bm} ji ne khud check kiya tha.",
              "And there was no loan or locker on this account, only savings — {bm} checked that himself."),
            V("मुझे {days} दिन में लिखित जवाब चाहिए, फ़ोन पर आश्वासन से काम नहीं चलेगा।",
              "Mujhe {days} din mein likhit jawaab chaahiye, phone par aashwaasan se kaam nahin chalega.",
              "I need a written reply within {days} days; an assurance over the phone will not do."),
        ),
        L(
            V("प्लीज़ मुझे इस शिकायत का एक रेफ़रेंस नंबर दे दीजिए, {name} के नाम से।",
              "Please mujhe is shikaayat ka ek reference number de dijiye, {name} ke naam se.",
              "Please give me a reference number for this complaint, in the name of {name}."),
            V("इतनी बात के बाद भी कुछ नहीं हुआ तो {phone} पर मुझे ख़ुद कॉल करके बताइएगा।",
              "Itni baat ke baad bhi kuch nahin hua to {phone} par mujhe khud call karke bataaiyega.",
              "If nothing happens even after all this, please call me yourself on {phone} and tell me."),
        ),
    ],
)


# --------------------------------------------------------------------------
# 2. A home loan whose sanction letter does not match what was promised
# --------------------------------------------------------------------------

def b_home_loan(rng):
    name, g, _ = S.gendered(rng)
    want_lakh = rng.randrange(28, 70)
    wrong_lakh = want_lakh + rng.choice([-3, -2, 2, 3])
    extra_th = rng.choice([0, 50, 25, 75])
    want = want_lakh * 100000 + extra_th * 1000
    price = want + rng.randrange(8, 22) * 100000
    rate_half = rng.randrange(15, 21)          # 7.5 % to 10 %
    rate_letter_w = rate_half // 2 + 1
    rate_letter_f = rng.choice([1, 2, 3, 4])
    salary = rng.randrange(70, 190) * 1000
    emi_cap = round(salary * rng.choice([0.3, 0.35, 0.4]) / 1000) * 1000
    fee = rng.randrange(8, 26) * 1000
    return dict(
        name=name, finance=S.pick(rng, E.BANK), city=S.pick(rng, E.CITY),
        agent=S.person(rng, "m"), want=num(want), wrong=num(wrong_lakh * 100000),
        price=num(price), rate1=percent(rate_half),
        rate2=decimal(rate_letter_w, rate_letter_f),
        salary=num(salary), emi=num(emi_cap), fee=num(fee),
        d1=S.a_date(rng), days=small(rng.choice([3, 4, 5, 7])),
        phone=S.phone(rng), **g)


sc_home_loan = Scenario(
    "home_loan", "Home loan amount and interest rate",
    ["banking", "amounts", "self-correction", "negation", "condition"],
    b_home_loan,
    [
        L(
            V("{greet}, मेरा नाम {name} है, मुझे {finance} से होम लोन के बारे में बात करनी थी।",
              "{greet}, mera naam {name} hai, mujhe {finance} se home loan ke baare mein baat karni thi.",
              "{greet}, my name is {name}; I wanted to talk about a home loan from {finance}."),
            V("{greet}, {name} {g_bol} {city} से, {finance} में मेरी होम लोन फ़ाइल चल रही है।",
              "{greet}, {name} {g_bol} {city} se, {finance} mein meri home loan file chal rahi hai.",
              "{greet}, this is {name} from {city}; my home loan file is in process at {finance}."),
        ),
        L(
            V("मुझे कुल {wrong} का लोन चाहिए था, सॉरी, {wrong} नहीं, {want} चाहिए।",
              "Mujhe kul {wrong} ka loan chaahiye tha, sorry, {wrong} nahin, {want} chaahiye.",
              "I need a loan of {wrong} in all — sorry, not {wrong}, I need {want}."),
            V("लोन अमाउंट {wrong} लिखवाया था, पर अब ठीक से देखा तो {want} बनता है।",
              "Loan amount {wrong} likhvaaya tha, par ab theek se dekha to {want} banta hai.",
              "I had the loan amount put down as {wrong}, but having looked at it properly it comes to {want}."),
        ),
        OPT(
            V("फ़्लैट की क़ीमत {price} है और बाक़ी पैसा मैं अपनी सेविंग्स से {g_dunga}।",
              "Flat ki keemat {price} hai aur baaki paisa main apni savings se {g_dunga}.",
              "The price of the flat is {price}, and I will pay the rest from my savings."),
            V("मकान {price} का है, डाउन पेमेंट मेरे पास तैयार है, {d1} तक दे {g_sakta}।",
              "Makaan {price} ka hai, down payment mere paas taiyaar hai, {d1} tak de {g_sakta}.",
              "The house costs {price}; I have the down payment ready and can pay it by {d1}."),
        ),
        L(
            V("आपके एजेंट {agent} ने बोला था कि इंटरेस्ट रेट {rate1} होगा, पर लेटर में {rate2} लिखा है।",
              "Aapke agent {agent} ne bola tha ki interest rate {rate1} hoga, par letter mein {rate2} likha hai.",
              "Your agent {agent} had said the interest rate would be {rate1}, but the letter says {rate2}."),
            V("{agent} जी ने फ़ोन पर {rate1} बताया था, और सैंक्शन लेटर में {rate2} आ गया है।",
              "{agent} ji ne phone par {rate1} bataaya tha, aur sanction letter mein {rate2} aa gaya hai.",
              "{agent} had told me {rate1} over the phone, and the sanction letter has come with {rate2}."),
        ),
        OPT(
            V("मेरी सैलरी हर महीने {salary} है, तो {emi} से ज़्यादा की ईएमआई मैं नहीं भर {g_paunga}।",
              "Meri salary har mahine {salary} hai, to {emi} se zyaada ki EMI main nahin bhar {g_paunga}.",
              "My salary is {salary} a month, so I will not be able to pay an EMI of more than {emi}."),
            V("घर का ख़र्चा निकालकर {emi} तक की किश्त ही बनती है, {salary} की सैलरी में इससे ऊपर मुश्किल है।",
              "Ghar ka kharcha nikaalkar {emi} tak ki kisht hi banti hai, {salary} ki salary mein isse oopar mushkil hai.",
              "After household expenses only an instalment of up to {emi} works out; on a salary of {salary} anything above that is difficult."),
        ),
        L(
            V("अगर रेट {rate1} पर नहीं आया, तो मैं {want} का ये लोन आपसे नहीं {g_loonga}।",
              "Agar rate {rate1} par nahin aaya, to main {want} ka ye loan aapse nahin {g_loonga}.",
              "If the rate does not come down to {rate1}, I will not take this loan of {want} from you."),
            V("रेट {rate2} रहा तो मुझे {want} के लिए दूसरे बैंक में फ़ाइल डालनी पड़ेगी, मजबूरी है।",
              "Rate {rate2} raha to mujhe {want} ke liye doosre bank mein file daalni padegi, majboori hai.",
              "If the rate stays at {rate2} I will have to file for the {want} with another bank; I have no choice."),
        ),
        OPT(
            V("और हाँ, प्रोसेसिंग फ़ीस के जो {fee} आपने पहले ही काट लिए हैं, वो भी मुझे वापस चाहिए।",
              "Aur haan, processing fees ke jo {fee} aapne pehle hi kaat liye hain, wo bhi mujhe waapas chaahiye.",
              "And the {fee} you have already deducted as processing fees — I want that back as well."),
            V("{fee} की फ़ीस मैंने {d1} को जमा की थी, लोन न हुआ तो वो रिफ़ंड होनी चाहिए।",
              "{fee} ki fees maine {d1} ko jama ki thi, loan na hua to wo refund honi chaahiye.",
              "I paid the fee of {fee} on {d1}; if the loan does not go through, it should be refunded."),
        ),
        OPT(
            V("मेरे सारे डॉक्यूमेंट {d1} को ब्रांच में जमा हो चुके हैं, कोई पेपर बाक़ी नहीं है।",
              "Mere saare document {d1} ko branch mein jama ho chuke hain, koi paper baaki nahin hai.",
              "All my documents were submitted at the branch on {d1}; no paper is pending."),
            V("मेरा सिबिल स्कोर ठीक है और पुराना कोई लोन {finance} में बकाया नहीं है।",
              "Mera CIBIL score theek hai aur purana koi loan {finance} mein bakaaya nahin hai.",
              "My CIBIL score is fine, and I have no old loan outstanding with {finance}."),
        ),
        OPT(
            V("बिल्डर {d1} तक पेमेंट माँग रहा है, इसलिए मुझे जल्दी है।",
              "Builder {d1} tak payment maang raha hai, isliye mujhe jaldi hai.",
              "The builder is asking for payment by {d1}, which is why I am in a hurry."),
            V("{agent} जी से मेरी बात हो चुकी है, पर उन्होंने लिखकर कुछ नहीं दिया।",
              "{agent} ji se meri baat ho chuki hai, par unhone likhkar kuch nahin diya.",
              "I have already spoken to {agent}, but he has not given me anything in writing."),
        ),
        L(
            V("आप {days} दिन में {want} का रिवाइज़्ड सैंक्शन लेटर भेज दीजिए, तभी मैं आगे बढ़ {g_paunga}।",
              "Aap {days} din mein {want} ka revised sanction letter bhej dijiye, tabhi main aage badh {g_paunga}.",
              "Please send a revised sanction letter for {want} within {days} days; only then will I go ahead."),
            V("कृपया {days} दिन के अंदर {phone} पर साफ़ जवाब दीजिए कि रेट {rate1} होगा या नहीं।",
              "Kripya {days} din ke andar {phone} par saaf jawaab dijiye ki rate {rate1} hoga ya nahin.",
              "Please give me a clear answer on {phone} within {days} days on whether the rate will be {rate1} or not."),
        ),
    ],
)


SCENARIOS = [sc_bank_close, sc_home_loan]


# Openers that do not begin with a greeting. Every script used to start with
# "नमस्ते" or "हैलो"; a speaker just as often launches straight into the problem.
sc_bank_close.lines[0].variants += [
    V("मेरा नाम {name} है, और {bank} के एक बंद खाते को लेकर परेशानी हो गई है।",
      "Mera naam {name} hai, aur {bank} ke ek band khaate ko lekar pareshaani ho gayi hai.",
      "My name is {name}, and I have run into trouble over a closed account at {bank}."),
    V("एक ज़रूरी बात बतानी थी, {d1} को बंद करवाए खाते से {amt} कट गए हैं।",
      "Ek zaroori baat bataani thi, {d1} ko band karvaaye khaate se {amt} kat gaye hain.",
      "I need to report something urgent: {amt} has gone from an account I closed on {d1}."),
]

sc_home_loan.lines[0].variants += [
    V("मेरा नाम {name} है, {finance} के सैंक्शन लेटर में कुछ ग़लत लग रहा है।",
      "Mera naam {name} hai, {finance} ke sanction letter mein kuch galat lag raha hai.",
      "My name is {name}, and something looks wrong in the sanction letter from {finance}."),
    V("{finance} से आया लेटर मेरे सामने रखा है, और उसमें रेट {rate2} लिखा हुआ है।",
      "{finance} se aaya letter mere saamne rakha hai, aur usmein rate {rate2} likha hua hai.",
      "The letter from {finance} is lying in front of me, and it says a rate of {rate2}."),
]
