# Banking, part two: payments, ATMs, cheques and deposits.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, digits, num, percent, small


# --------------------------------------------------------------------------
# A UPI payment that left the account but never arrived
# --------------------------------------------------------------------------

def b_upi_fail(rng):
    name, g, _ = S.gendered(rng)
    amt_n = rng.randrange(5, 60) * 500
    wrong_n = amt_n + rng.choice([-1000, -500, 500, 1000])
    d1, d2 = S.two_dates(rng, 2, 12)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), payee=S.person(rng),
        amt=num(amt_n), wrong=num(max(500, wrong_n)), d1=d1, d2=d2,
        time=clock(rng.choice([9, 10, 11, 4, 6, 7]), rng.choice([0, 15, 30]),
                   rng.choice(["subah", "shaam", None])),
        ref=S.numeric_code(rng, 12, [4, 4, 4]),
        cno=S.alpha_code(rng, 2, 6, [2, 3, 3]),
        days=small(rng.choice([4, 5, 6, 8, 10])), phone=S.phone(rng),
        shop=S.pick(rng, E.SHOP), **g)


sc_upi_fail = Scenario(
    "upi_fail", "A UPI payment debited but not received",
    ["banking", "digits", "negation", "condition", "self-correction"],
    b_upi_fail,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, {bank} के यूपीआई पेमेंट को लेकर शिकायत है।",
              "{greet}, main {name} {g_bol}, {bank} ke UPI payment ko lekar shikaayat hai.",
              "{greet}, this is {name}; I have a complaint about a UPI payment through {bank}."),
            V("{greet}, {name} {g_bol}, मेरा एक यूपीआई ट्रांसफ़र {bank} से फँस गया है।",
              "{greet}, {name} {g_bol}, mera ek UPI transfer {bank} se phans gaya hai.",
              "{greet}, this is {name}; a UPI transfer of mine through {bank} has got stuck."),
        ),
        L(
            V("{d1} को {time} मैंने {payee} को {amt} रुपये भेजे थे।",
              "{d1} ko {time} maine {payee} ko {amt} rupaye bheje the.",
              "On {d1} at {time} I sent {amt} rupees to {payee}."),
            V("मैंने {payee} को {wrong} भेजे थे, नहीं, {amt} भेजे थे, {d1} को।",
              "Maine {payee} ko {wrong} bheje the, nahin, {amt} bheje the, {d1} ko.",
              "I sent {payee} {wrong} — no, I sent {amt}, on {d1}."),
        ),
        L(
            V("पैसे मेरे खाते से कट गए, पर {payee} तक पहुँचे ही नहीं।",
              "Paise mere khaate se kat gaye, par {payee} tak pahunche hi nahin.",
              "The money was debited from my account but never reached {payee} at all."),
            V("{amt} कट तो गए, लेकिन दूसरी तरफ़ क्रेडिट नहीं हुआ।",
              "{amt} kat to gaye, lekin doosri taraf credit nahin hua.",
              "The {amt} was deducted, but it was not credited at the other end."),
        ),
        L(
            V("यूपीआई रेफ़रेंस नंबर है {ref}, ये ऐप में साफ़ दिख रहा है।",
              "UPI reference number hai {ref}, ye app mein saaf dikh raha hai.",
              "The UPI reference number is {ref}; it shows clearly in the app."),
            V("ट्रांज़ैक्शन आईडी {ref} है, आप इसी से चेक कर लीजिए।",
              "Transaction ID {ref} hai, aap isi se check kar lijiye.",
              "The transaction ID is {ref}; please check with that."),
        ),
        OPT(
            V("मैंने {d2} को कस्टमर केयर पर कॉल किया था, कंप्लेंट नंबर {cno} मिला था।",
              "Maine {d2} ko customer care par call kiya tha, complaint number {cno} mila tha.",
              "I called customer care on {d2} and was given complaint number {cno}."),
            V("{d2} को मैंने ऐप में शिकायत डाली थी, नंबर {cno} आया था।",
              "{d2} ko maine app mein shikaayat daali thi, number {cno} aaya tha.",
              "On {d2} I raised a complaint in the app and got number {cno}."),
        ),
        OPT(
            V("उन्होंने कहा था अड़तालीस घंटे में पैसा वापस आ जाएगा, पर {days} दिन हो गए।",
              "Unhone kaha tha adtaalees ghante mein paisa waapas aa jaayega, par {days} din ho gaye.",
              "They said the money would come back within forty-eight hours, but {days} days have passed."),
            V("तब से {days} दिन निकल गए और अभी तक कुछ नहीं हुआ।",
              "Tab se {days} din nikal gaye aur abhi tak kuch nahin hua.",
              "{days} days have gone by since then and nothing has happened so far."),
        ),
        L(
            V("मैंने दोबारा पेमेंट नहीं किया, और {payee} ने भी कोई पैसा नहीं लिया।",
              "Maine dobaara payment nahin kiya, aur {payee} ne bhi koi paisa nahin liya.",
              "I did not make the payment again, and {payee} has not received any money either."),
            V("न मुझे रिफ़ंड मिला, न {payee} के खाते में {amt} गए।",
              "Na mujhe refund mila, na {payee} ke khaate mein {amt} gaye.",
              "I got no refund, and {amt} never went into the account of {payee} either."),
        ),
        OPT(
            V("पेमेंट {shop} के लिए थी, उनका सामान अब तक रुका हुआ है।",
              "Payment {shop} ke liye thi, unka saamaan ab tak ruka hua hai.",
              "The payment was for {shop}, and their goods are still held up because of it."),
            V("मेरे पास ऐप का स्क्रीनशॉट है, उसमें {ref} साफ़ लिखा है।",
              "Mere paas app ka screenshot hai, usmein {ref} saaf likha hai.",
              "I have a screenshot from the app with {ref} written clearly on it."),
        ),
        L(
            V("अगर {days} दिन में {amt} वापस नहीं आए, तो मैं लिखित शिकायत {g_karunga}।",
              "Agar {days} din mein {amt} waapas nahin aaye, to main likhit shikaayat {g_karunga}.",
              "If the {amt} does not come back within {days} days, I will file a written complaint."),
            V("अगर {ref} पर रिफ़ंड नहीं हुआ, तो मुझे {bank} के नोडल ऑफ़िसर तक जाना पड़ेगा।",
              "Agar {ref} par refund nahin hua, to mujhe {bank} ke nodal officer tak jaana padega.",
              "If no refund comes against {ref}, I will have to go to the nodal officer of {bank}."),
        ),
        OPT(
            V("प्लीज़ {phone} पर मुझे स्टेटस बता दीजिए, मैं इंतज़ार {g_karunga}।",
              "Please {phone} par mujhe status bata dijiye, main intezaar {g_karunga}.",
              "Please let me know the status on {phone}; I will wait."),
            V("मुझे {phone} पर एक मैसेज कर दीजिए कि कब तक पैसा आएगा।",
              "Mujhe {phone} par ek message kar dijiye ki kab tak paisa aayega.",
              "Please send me a message on {phone} saying by when the money will come."),
        ),
    ],
)


# --------------------------------------------------------------------------
# An ATM that debited the account without giving the cash
# --------------------------------------------------------------------------

def b_atm_fail(rng):
    name, g, _ = S.gendered(rng)
    amt_n = rng.randrange(2, 21) * 500
    wrong_n = amt_n + rng.choice([-500, 500, 1000])
    bal1 = amt_n + rng.randrange(10, 90) * 1000
    return dict(
        name=name, bank=S.pick(rng, E.BANK), locality=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY), amt=num(amt_n), wrong=num(max(500, wrong_n)),
        bal1=num(bal1), bal2=num(bal1 - amt_n), d1=S.a_date(rng),
        d2=S.a_date(rng),
        time=clock(rng.choice([8, 9, 11, 5, 7]), rng.choice([0, 15, 30, 45]),
                   rng.choice(["subah", "shaam", "raat"])),
        atm=S.alpha_code(rng, 2, 4), ref=S.numeric_code(rng, 10, [3, 3, 4]),
        days=small(rng.choice([3, 5, 7, 10])), phone=S.phone(rng), **g)


sc_atm_fail = Scenario(
    "atm_fail", "An ATM debited the account but gave no cash",
    ["banking", "amounts", "digits", "negation", "condition", "self-correction"],
    b_atm_fail,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {city} से, एटीएम से पैसे नहीं निकले पर कट गए।",
              "{greet}, main {name} {g_bol} {city} se, ATM se paise nahin nikle par kat gaye.",
              "{greet}, this is {name} from {city}; the ATM did not give me cash but the money was deducted."),
            V("{greet}, {name} {g_bol}, {bank} के एटीएम को लेकर एक दिक़्क़त हो गई है।",
              "{greet}, {name} {g_bol}, {bank} ke ATM ko lekar ek dikkat ho gayi hai.",
              "{greet}, this is {name}; I have run into a problem with a {bank} ATM."),
        ),
        L(
            V("{d1} को {time} मैंने {locality} वाले एटीएम से {amt} निकाले थे।",
              "{d1} ko {time} maine {locality} waale ATM se {amt} nikaale the.",
              "On {d1} at {time} I withdrew {amt} from the ATM at {locality}."),
            V("मैंने {wrong} निकाले थे, सॉरी, {amt} निकाले थे, {locality} के एटीएम से।",
              "Maine {wrong} nikaale the, sorry, {amt} nikaale the, {locality} ke ATM se.",
              "I withdrew {wrong} — sorry, I withdrew {amt}, from the ATM at {locality}."),
        ),
        L(
            V("{d1} को मशीन से नोट निकले ही नहीं, पर मैसेज आ गया कि {amt} डेबिट हो गए।",
              "{d1} ko machine se note nikle hi nahin, par message aa gaya ki {amt} debit ho gaye.",
              "On {d1} no notes came out of the machine, but a message arrived saying {amt} had been debited."),
            V("स्क्रीन पर एरर आ गया और {amt} खाते से कट गए, {time} तक कैश हाथ में नहीं आया।",
              "Screen par error aa gaya aur {amt} khaate se kat gaye, {time} tak cash haath mein nahin aaya.",
              "An error came up on the screen and {amt} was deducted; right up to {time} no cash came into my hand."),
        ),
        L(
            V("स्लिप में ट्रांज़ैक्शन सक्सेसफ़ुल लिखा है, और एटीएम आईडी {atm} है।",
              "Slip mein transaction successful likha hai, aur ATM ID {atm} hai.",
              "The slip says the transaction was successful, and the ATM ID is {atm}."),
            V("एटीएम नंबर {atm} है, मशीन {locality} की मार्केट वाली है।",
              "ATM number {atm} hai, machine {locality} ki market waali hai.",
              "The ATM number is {atm}; the machine is the one in the {locality} market."),
        ),
        OPT(
            V("निकालने से पहले बैलेंस {bal1} था, और अब {bal2} दिख रहा है।",
              "Nikaalne se pehle balance {bal1} tha, aur ab {bal2} dikh raha hai.",
              "Before the withdrawal the balance was {bal1}, and now it shows {bal2}."),
            V("पासबुक में भी {bal2} ही चढ़ा है, यानी पैसा कट चुका है।",
              "Passbook mein bhi {bal2} hi chadha hai, yaani paisa kat chuka hai.",
              "The passbook also shows {bal2}, which means the money has already gone."),
        ),
        OPT(
            V("मेरे साथ कोई और नहीं था, और कार्ड मैंने {d1} के बाद किसी को नहीं दिया।",
              "Mere saath koi aur nahin tha, aur card maine {d1} ke baad kisi ko nahin diya.",
              "Nobody else was with me, and I have not given the card to anyone since {d1}."),
            V("उस एटीएम पर गार्ड भी नहीं था, वरना {d1} को ही शिकायत लिखवा देते।",
              "Us ATM par guard bhi nahin tha, warna {d1} ko hi shikaayat likhva dete.",
              "There was no guard at that ATM either, otherwise it would have been reported on {d1} itself."),
        ),
        OPT(
            V("कस्टमर केयर ने {d2} को कंप्लेंट नंबर {ref} दिया था।",
              "Customer care ne {d2} ko complaint number {ref} diya tha.",
              "Customer care gave me complaint number {ref} on {d2}."),
            V("{d2} को मैंने ब्रांच में भी फ़ॉर्म भरा था, रसीद नंबर {ref} है।",
              "{d2} ko maine branch mein bhi form bhara tha, raseed number {ref} hai.",
              "On {d2} I also filled in a form at the branch; the receipt number is {ref}."),
        ),
        L(
            V("अगर {days} दिन में {amt} वापस नहीं आए, तो मैं लिखित शिकायत {g_karunga}।",
              "Agar {days} din mein {amt} waapas nahin aaye, to main likhit shikaayat {g_karunga}.",
              "If the {amt} does not come back within {days} days, I will file a written complaint."),
            V("{days} दिन से ज़्यादा हुआ तो मुझे कंज़्यूमर फ़ोरम में जाना पड़ेगा।",
              "{days} din se zyaada hua to mujhe consumer forum mein jaana padega.",
              "If it goes beyond {days} days, I will have to go to the consumer forum."),
        ),
        L(
            V("मेरा मोबाइल नंबर {phone} है, अपडेट इसी पर भेजिएगा।",
              "Mera mobile number {phone} hai, update isi par bhejiyega.",
              "My mobile number is {phone}; please send the update to this one."),
            V("कृपया {phone} पर बता दीजिए कि रिवर्सल कब तक हो जाएगा।",
              "Kripya {phone} par bata dijiye ki reversal kab tak ho jaayega.",
              "Please tell me on {phone} by when the reversal will be done."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A cheque that bounced although the balance was there
# --------------------------------------------------------------------------

def b_cheque(rng):
    name, g, _ = S.gendered(rng)
    amt_n = rng.randrange(10, 120) * 1000
    bal = amt_n + rng.randrange(5, 60) * 1000
    right = "".join(str(rng.randrange(10)) for _ in range(4))
    second = str((int(right[1]) + rng.choice([1, 3, 6, 9])) % 10)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), payee=S.person(rng),
        amt=num(amt_n), bal=num(bal),
        charge=num(rng.choice([250, 300, 500, 600, 750])),
        chq=S.numeric_code(rng, 6, [3, 3]), d1=S.a_date(rng),
        w4=digits(right[0] + second), r4=digits(right),
        days=small(rng.choice([3, 5, 7, 10])), phone=S.phone(rng),
        bm=S.person(rng), **g)


sc_cheque = Scenario(
    "cheque_bounce", "A cheque bounced although the balance was there",
    ["banking", "amounts", "digits", "negation", "condition", "self-correction"],
    b_cheque,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, {bank} में मेरा करंट अकाउंट है।",
              "{greet}, main {name} {g_bol}, {bank} mein mera current account hai.",
              "{greet}, this is {name}; I have a current account with {bank}."),
            V("{greet}, {name} {g_bol}, एक चेक बाउंस होने की शिकायत करनी थी {bank} में।",
              "{greet}, {name} {g_bol}, ek cheque bounce hone ki shikaayat karni thi {bank} mein.",
              "{greet}, this is {name}; I wanted to complain to {bank} about a cheque that bounced."),
        ),
        L(
            V("मैंने {payee} को {amt} का चेक दिया था, चेक नंबर {chq}।",
              "Maine {payee} ko {amt} ka cheque diya tha, cheque number {chq}.",
              "I had given {payee} a cheque for {amt}, cheque number {chq}."),
            V("चेक नंबर {chq} {payee} के नाम का था, रक़म {amt} थी।",
              "Cheque number {chq} {payee} ke naam ka tha, raqam {amt} thi.",
              "Cheque number {chq} was in the name of {payee}, for an amount of {amt}."),
        ),
        L(
            V("{d1} को वो चेक बाउंस हो गया और ऊपर से {charge} का चार्ज भी लग गया।",
              "{d1} ko wo cheque bounce ho gaya aur oopar se {charge} ka charge bhi lag gaya.",
              "On {d1} that cheque bounced, and on top of that a charge of {charge} was levied."),
            V("बैंक ने {d1} को चेक लौटा दिया और {charge} काट लिए।",
              "Bank ne {d1} ko cheque lauta diya aur {charge} kaat liye.",
              "The bank returned the cheque on {d1} and deducted {charge}."),
        ),
        L(
            V("उस दिन मेरे खाते में {bal} थे, यानी चेक की रक़म से कहीं ज़्यादा।",
              "Us din mere khaate mein {bal} the, yaani cheque ki raqam se kahin zyaada.",
              "That day there was {bal} in my account, which is far more than the cheque amount."),
            V("स्टेटमेंट में साफ़ है कि {d1} को बैलेंस {bal} था, फिर चेक क्यों लौटा?",
              "Statement mein saaf hai ki {d1} ko balance {bal} tha, phir cheque kyun lauta?",
              "The statement clearly shows the balance on {d1} was {bal}, so why was the cheque returned?"),
        ),
        OPT(
            V("बैंक ने कारण इनसफ़िशिएंट फ़ंड्स लिखा है, जो ग़लत है, बैलेंस {bal} था।",
              "Bank ne kaaran insufficient funds likha hai, jo galat hai, balance {bal} tha.",
              "The bank has given the reason as insufficient funds, which is wrong — the balance was {bal}."),
            V("रिटर्न मेमो में साइन मिसमैच लिखा है, पर साइन वही है जो {bank} के रिकॉर्ड में है।",
              "Return memo mein sign mismatch likha hai, par sign wahi hai jo {bank} ke record mein hai.",
              "The return memo says signature mismatch, but the signature is the same one that is in the records of {bank}."),
        ),
        OPT(
            V("मैंने चेक रोकने के लिए कोई स्टॉप पेमेंट नहीं लगाया था, {payee} से बात भी हो चुकी थी।",
              "Maine cheque rokne ke liye koi stop payment nahin lagaaya tha, {payee} se baat bhi ho chuki thi.",
              "I had not placed any stop payment on the cheque; I had already spoken to {payee} as well."),
            V("न मेरा खाता फ़्रीज़ था, न कोई लोन बकाया था {bank} में।",
              "Na mera khaata freeze tha, na koi loan bakaaya tha {bank} mein.",
              "My account was not frozen, nor was any loan outstanding with {bank}."),
        ),
        L(
            V("खाता नंबर के आख़िरी अंक {w4} हैं, नहीं नहीं, {r4} हैं।",
              "Khaata number ke aakhiri ank {w4} hain, nahin nahin, {r4} hain.",
              "The last digits of the account number are {w4} — no, no, {r4}."),
            V("अकाउंट के आख़िरी चार अंक {w4}, सॉरी, {r4} हैं, नोट कर लीजिए।",
              "Account ke aakhiri chaar ank {w4}, sorry, {r4} hain, note kar lijiye.",
              "The last four digits of the account are {w4} — sorry, {r4}; please note them down."),
        ),
        OPT(
            V("{payee} को अब दोबारा पेमेंट करनी पड़ी, और भरोसा अलग टूटा।",
              "{payee} ko ab dobaara payment karni padi, aur bharosa alag toota.",
              "I have had to pay {payee} all over again, and the trust is broken on top of that."),
            V("इस चक्कर में {payee} के साथ मेरा अगला ऑर्डर भी रुक गया है।",
              "Is chakkar mein {payee} ke saath mera agla order bhi ruk gaya hai.",
              "Because of all this my next order with {payee} has been held up too."),
        ),
        L(
            V("अगर {days} दिन में {charge} वापस नहीं हुए, तो मैं ब्रांच मैनेजर {bm} को लिखित {g_dunga}।",
              "Agar {days} din mein {charge} waapas nahin hue, to main branch manager {bm} ko likhit {g_dunga}.",
              "If the {charge} is not refunded within {days} days, I will put it in writing to the branch manager, {bm}."),
            V("{days} दिन में चार्ज रिवर्स कीजिए, वरना मुझे ओम्बड्समैन के पास जाना पड़ेगा।",
              "{days} din mein charge reverse kijiye, warna mujhe ombudsman ke paas jaana padega.",
              "Please reverse the charge within {days} days, otherwise I will have to go to the ombudsman."),
        ),
        L(
            V("कन्फ़र्मेशन {phone} पर भेज दीजिए, मैं यही नंबर इस्तेमाल {g_karunga}।",
              "Confirmation {phone} par bhej dijiye, main yahi number istemaal {g_karunga}.",
              "Please send the confirmation to {phone}; that is the number I use."),
            V("और एक बात, {chq} वाला चेक मुझे वापस चाहिए, रिकॉर्ड के लिए।",
              "Aur ek baat, {chq} waala cheque mujhe waapas chaahiye, record ke liye.",
              "One more thing — I want cheque number {chq} back, for my records."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A fixed deposit that matured without the interest being paid
# --------------------------------------------------------------------------

def b_fd(rng):
    name, g, _ = S.gendered(rng)
    principal = rng.randrange(1, 13) * 50000
    months = rng.choice([12, 18, 24, 36])
    rate_half = rng.randrange(12, 18)          # 6 % to 8.5 %
    interest = int(round(principal * (rate_half / 2) * months / 1200, -2))
    d1, d2 = S.two_dates(rng, 10, 25)
    right = "".join(str(rng.randrange(10)) for _ in range(5))
    second = str((int(right[1]) + rng.choice([2, 4, 7])) % 10)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), principal=num(principal),
        months=small(months), rate=percent(rate_half), interest=num(interest),
        total=num(principal + interest), d1=d1, d2=d2,
        wfd=digits(right[0] + second), fd=digits(right),
        days=small(rng.choice([3, 5, 7, 10])), phone=S.phone(rng),
        branch=S.pick(rng, E.LOCALITY), **g)


sc_fd = Scenario(
    "fd_maturity", "A matured fixed deposit paid without interest",
    ["banking", "amounts", "dates", "negation", "condition", "self-correction"],
    b_fd,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, {bank} की {branch} ब्रांच में मेरी एफ़डी थी।",
              "{greet}, main {name} {g_bol}, {bank} ki {branch} branch mein meri FD thi.",
              "{greet}, this is {name}; I had a fixed deposit at the {branch} branch of {bank}."),
            V("{greet}, {name} {g_bol}, एफ़डी मैच्योरिटी के पैसे को लेकर बात करनी थी।",
              "{greet}, {name} {g_bol}, FD maturity ke paise ko lekar baat karni thi.",
              "{greet}, this is {name}; I wanted to talk about the money from an FD maturity."),
        ),
        L(
            V("मैंने {d1} को {principal} की एफ़डी करवाई थी, {months} महीने के लिए।",
              "Maine {d1} ko {principal} ki FD karvaayi thi, {months} mahine ke liye.",
              "On {d1} I made a fixed deposit of {principal}, for {months} months."),
            V("{months} महीने की एफ़डी थी, रक़म {principal}, तारीख़ {d1}।",
              "{months} mahine ki FD thi, raqam {principal}, taareekh {d1}.",
              "It was a deposit of {principal} for {months} months, made on {d1}."),
        ),
        L(
            V("रेट {rate} था, तो मैच्योरिटी पर मुझे {total} मिलने चाहिए थे।",
              "Rate {rate} tha, to maturity par mujhe {total} milne chaahiye the.",
              "The rate was {rate}, so at maturity I should have received {total}."),
            V("{rate} के हिसाब से ब्याज {interest} बनता है, यानी कुल {total}।",
              "{rate} ke hisaab se byaaj {interest} banta hai, yaani kul {total}.",
              "At {rate} the interest works out to {interest}, making {total} in all."),
        ),
        L(
            V("{d2} को एफ़डी मैच्योर हुई, पर खाते में सिर्फ़ {principal} आए।",
              "{d2} ko FD mature hui, par khaate mein sirf {principal} aaye.",
              "The deposit matured on {d2}, but only {principal} came into the account."),
            V("मैच्योरिटी {d2} की थी, और {interest} का ब्याज अब तक नहीं आया।",
              "Maturity {d2} ki thi, aur {interest} ka byaaj ab tak nahin aaya.",
              "The maturity was on {d2}, and the interest of {interest} has not come even now."),
        ),
        L(
            V("एफ़डी नंबर {wfd} है, नहीं नहीं, {fd} है।",
              "FD number {wfd} hai, nahin nahin, {fd} hai.",
              "The FD number is {wfd} — no, no, it is {fd}."),
            V("रसीद पर नंबर {wfd}, सॉरी, {fd} लिखा है।",
              "Raseed par number {wfd}, sorry, {fd} likha hai.",
              "The receipt has the number {wfd} — sorry, {fd} — written on it."),
        ),
        OPT(
            V("मैंने रिन्यूअल के लिए नहीं कहा था, मुझे {d2} को पूरा पैसा चाहिए था।",
              "Maine renewal ke liye nahin kaha tha, mujhe {d2} ko poora paisa chaahiye tha.",
              "I had not asked for a renewal; I needed the full amount on {d2}."),
            V("न मैंने ऑटो रिन्यू चुना था, न {bank} ने मुझसे पूछा था।",
              "Na maine auto renew chuna tha, na {bank} ne mujhse poocha tha.",
              "I had not chosen auto-renewal, nor did {bank} ask me about it."),
        ),
        OPT(
            V("{d1} की ओरिजिनल रसीद मेरे पास है, ब्रांच में दिखा {g_sakta}।",
              "{d1} ki original raseed mere paas hai, branch mein dikha {g_sakta}.",
              "I have the original receipt from {d1} and can show it at the branch."),
            V("टीडीएस कटा हो तो सर्टिफ़िकेट भी दीजिए, {interest} पर कितना कटा है।",
              "TDS kata ho to certificate bhi dijiye, {interest} par kitna kata hai.",
              "If TDS has been deducted, please give me the certificate too, showing how much was taken on {interest}."),
        ),
        OPT(
            V("{branch} ब्रांच में दो बार जाकर पूछ चुके हैं, हर बार कहते हैं सिस्टम अपडेट नहीं है।",
              "{branch} branch mein do baar jaakar pooch chuke hain, har baar kehte hain system update nahin hai.",
              "I have been to the {branch} branch twice to ask, and each time they say the system is not updated."),
            V("पैसा उसी खाते में आना है जो {bank} में {name} के नाम पर है।",
              "Paisa usi khaate mein aana hai jo {bank} mein {name} ke naam par hai.",
              "The money has to come into the same account at {bank} that is in the name of {name}."),
        ),
        L(
            V("अगर {days} दिन में {interest} नहीं आया, तो मैं शिकायत दर्ज {g_karunga}।",
              "Agar {days} din mein {interest} nahin aaya, to main shikaayat darj {g_karunga}.",
              "If the {interest} does not come within {days} days, I will register a complaint."),
            V("{days} दिन में ब्याज नहीं आया तो मुझे ऊपर लिखना पड़ेगा, ये ठीक नहीं है।",
              "{days} din mein byaaj nahin aaya to mujhe oopar likhna padega, ye theek nahin hai.",
              "If the interest does not come within {days} days I will have to write to the higher office; this is not right."),
        ),
    ],
)


SCENARIOS = [sc_upi_fail, sc_atm_fail, sc_cheque, sc_fd]


# Openers that do not begin with a greeting.
sc_upi_fail.lines[0].variants += [
    V("{d1} को किया हुआ एक यूपीआई पेमेंट अटक गया है, इसी बारे में बात करनी थी।",
      "{d1} ko kiya hua ek UPI payment atak gaya hai, isi baare mein baat karni thi.",
      "A UPI payment I made on {d1} has got stuck, and that is what I wanted to talk about."),
    V("{name} {g_bol}, {payee} को भेजा पैसा न उन्हें मिला न मुझे वापस आया।",
      "{name} {g_bol}, {payee} ko bheja paisa na unhein mila na mujhe waapas aaya.",
      "This is {name}; the money I sent {payee} neither reached them nor came back to me."),
]

sc_atm_fail.lines[0].variants += [
    V("{locality} के एटीएम से {d1} को पैसे नहीं निकले, पर खाते से कट गए।",
      "{locality} ke ATM se {d1} ko paise nahin nikle, par khaate se kat gaye.",
      "The ATM at {locality} gave me no cash on {d1}, but my account was debited."),
    V("{name} {g_bol} {city} से, एक एटीएम ट्रांज़ैक्शन की शिकायत करनी है।",
      "{name} {g_bol} {city} se, ek ATM transaction ki shikaayat karni hai.",
      "This is {name} from {city}; I have a complaint about an ATM transaction."),
]

sc_cheque.lines[0].variants += [
    V("चेक नंबर {chq} बाउंस हो गया है, जबकि खाते में पूरे पैसे पड़े थे।",
      "Cheque number {chq} bounce ho gaya hai, jabki khaate mein poore paise pade the.",
      "Cheque number {chq} has bounced, even though the money was sitting in the account."),
    V("{name} {g_bol}, {bank} ने मेरा एक चेक ग़लत कारण से लौटा दिया है।",
      "{name} {g_bol}, {bank} ne mera ek cheque galat kaaran se lauta diya hai.",
      "This is {name}; {bank} has returned a cheque of mine for the wrong reason."),
]

sc_fd.lines[0].variants += [
    V("{d2} को मेरी एफ़डी मैच्योर हुई थी, पर पूरा पैसा खाते में नहीं आया।",
      "{d2} ko meri FD mature hui thi, par poora paisa khaate mein nahin aaya.",
      "My fixed deposit matured on {d2}, but the full amount did not come into the account."),
    V("{name} {g_bol}, {principal} की एफ़डी के ब्याज को लेकर बात करनी थी।",
      "{name} {g_bol}, {principal} ki FD ke byaaj ko lekar baat karni thi.",
      "This is {name}; I wanted to talk about the interest on a fixed deposit of {principal}."),
]
