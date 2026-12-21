# Travel, home and health cover, transfers and mis-selling.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, digits, num, percent, small


def b_travel_ins(rng):
    name, g, _ = S.gendered(rng)
    claim = rng.randrange(8, 90) * 1000
    paid = int(claim * rng.choice([0.2, 0.3, 0.4]) // 500) * 500
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, insurer=S.pick(rng, E.INSURER), city=S.pick(rng, E.CITY),
        to=S.pick(rng, E.CITY), claim=num(claim), paid=num(paid),
        left=num(claim - paid), d1=d1, d2=d2,
        policy=S.alpha_code(rng, 2, 7, [2, 3, 4]),
        cno=S.alpha_code(rng, 2, 6, [2, 3, 3]), phone=S.phone(rng),
        days=small(rng.choice([5, 7, 10])),
        hospital=S.pick(rng, E.HOSPITAL), **g)


sc_travel_ins = Scenario(
    "travel_insurance", "A travel insurance claim settled short",
    ["insurance", "travel", "amounts", "negation", "condition", "self-correction"],
    b_travel_ins,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, ट्रैवल इंश्योरेंस का क्लेम अटका हुआ है।",
              "{greet}, main {name} {g_bol}, travel insurance ka claim atka hua hai.",
              "{greet}, this is {name}; a travel insurance claim is stuck."),
            V("{greet}, {name} {g_bol} {city} से, {insurer} से क्लेम का पैसा कम मिला है।",
              "{greet}, {name} {g_bol} {city} se, {insurer} se claim ka paisa kam mila hai.",
              "{greet}, this is {name} from {city}; too little has come from {insurer} on a claim."),
            V("पॉलिसी {policy} पर {claim} का क्लेम लगाया था, मिला सिर्फ़ {paid}।",
              "Policy {policy} par {claim} ka claim lagaaya tha, mila sirf {paid}.",
              "I filed a claim of {claim} on policy {policy}, and only {paid} has come."),
            V("{name} {g_bol}, {to} की यात्रा में जो ख़र्चा हुआ, वो अभी तक नहीं मिला।",
              "{name} {g_bol}, {to} ki yaatra mein jo kharcha hua, wo abhi tak nahin mila.",
              "This is {name}; the expense I had on the trip to {to} has still not come back."),
        ),
        L(
            V("पॉलिसी नंबर {policy} है, और यात्रा {d1} को {to} की थी।",
              "Policy number {policy} hai, aur yaatra {d1} ko {to} ki thi.",
              "The policy number is {policy}, and the trip was to {to} on {d1}."),
            V("{d1} को {to} में तबीयत बिगड़ गई थी, {hospital} में भर्ती होना पड़ा।",
              "{d1} ko {to} mein tabiyat bigad gayi thi, {hospital} mein bharti hona pada.",
              "On {d1} I fell ill in {to} and had to be admitted at {hospital}."),
        ),
        L(
            V("कुल ख़र्चा {claim} का हुआ, और आपने {paid} ही पास किया।",
              "Kul kharcha {claim} ka hua, aur aapne {paid} hi paas kiya.",
              "The total expense was {claim}, and you have approved only {paid}."),
            V("ख़र्चा {paid} का नहीं, सॉरी, {claim} का था, {left} अब भी बाक़ी है।",
              "Kharcha {paid} ka nahin, sorry, {claim} ka tha, {left} ab bhi baaki hai.",
              "The expense was not {paid} — sorry, it was {claim}, and {left} is still due."),
        ),
        OPT(
            V("सारे बिल और डिस्चार्ज समरी {d2} को ही भेज दिए थे।",
              "Saare bill aur discharge summary {d2} ko hi bhej diye the.",
              "I sent all the bills and the discharge summary on {d2} itself."),
            V("{hospital} की रसीदें असली हैं, चाहें तो वहाँ से मिला लीजिए।",
              "{hospital} ki raseedein asli hain, chaahein to wahaan se mila lijiye.",
              "The receipts from {hospital} are genuine; check with them if you wish."),
        ),
        L(
            V("मैंने यात्रा से पहले कोई बीमारी छिपाई नहीं थी, फ़ॉर्म में सब लिखा था।",
              "Maine yaatra se pehle koi beemaari chhipaayi nahin thi, form mein sab likha tha.",
              "I hid no illness before the trip; everything was written on the form."),
            V("न मैंने पॉलिसी {policy} देर से ली, न कोई शर्त तोड़ी।",
              "Na maine policy {policy} der se li, na koi shart todi.",
              "I neither took policy {policy} late nor broke any condition."),
        ),
        OPT(
            V("{d2} को कस्टमर केयर पर बात की थी, नंबर {cno} मिला था।",
              "{d2} ko customer care par baat ki thi, number {cno} mila tha.",
              "I spoke to customer care on {d2} and was given number {cno}."),
            V("शिकायत {cno} पर अब तक कोई लिखित जवाब नहीं आया।",
              "Shikaayat {cno} par ab tak koi likhit jawaab nahin aaya.",
              "No written reply has come on complaint {cno} so far."),
        ),
        OPT(
            V("कटौती किस मद में हुई, ये {policy} के लेटर में कहीं नहीं लिखा।",
              "Katauti kis mad mein hui, ye {policy} ke letter mein kahin nahin likha.",
              "Under what head the deduction was made is written nowhere in the letter for {policy}."),
            V("मुझे {left} का पूरा हिसाब चाहिए, आइटम के हिसाब से।",
              "Mujhe {left} ka poora hisaab chaahiye, item ke hisaab se.",
              "I want a full item-wise account of the {left}."),
        ),
        OPT(
            V("{to} में अकेला {g_gaya} था, वहाँ उधार लेकर बिल भरना पड़ा।",
              "{to} mein akela {g_gaya} tha, wahaan udhaar lekar bill bharna pada.",
              "I had gone to {to} alone and had to borrow to pay the bill there."),
            V("कवर की लिमिट {claim} से कहीं ज़्यादा थी, ये पॉलिसी में साफ़ लिखा है।",
              "Cover ki limit {claim} se kahin zyaada thi, ye policy mein saaf likha hai.",
              "The cover limit was far above {claim}; that is clearly written in the policy."),
        ),
        L(
            V("अगर {days} दिन में {left} नहीं आया, तो मैं लोकपाल के पास {g_jaunga}।",
              "Agar {days} din mein {left} nahin aaya, to main lokpal ke paas {g_jaunga}.",
              "If the {left} does not come within {days} days, I will go to the ombudsman."),
            V("{days} दिन में हिसाब ठीक कीजिए, वरना मुझे शिकायत दर्ज करवानी पड़ेगी।",
              "{days} din mein hisaab theek kijiye, warna mujhe shikaayat darj karvaani padegi.",
              "Please correct the account within {days} days, otherwise I will have to register a complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि बाक़ी पैसा कब तक आएगा।",
              "Kripya {phone} par bata dijiye ki baaki paisa kab tak aayega.",
              "Please tell me on {phone} by when the rest of the money will come."),
            V("{policy} का फ़ाइनल लेटर मुझे मेल और {phone} दोनों पर भेजिए।",
              "{policy} ka final letter mujhe mail aur {phone} dono par bhejiye.",
              "Please send me the final letter for {policy} both by email and to {phone}."),
        ),
    ],
)


def b_home_fire(rng):
    name, g, _ = S.gendered(rng)
    loss = rng.randrange(50, 400) * 1000
    offered = int(loss * rng.choice([0.3, 0.4, 0.5]) // 1000) * 1000
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, insurer=S.pick(rng, E.INSURER), city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY), apt=S.pick(rng, E.APARTMENT),
        loss=num(loss), offered=num(offered), left=num(loss - offered),
        d1=d1, d2=d2, policy=S.alpha_code(rng, 2, 6, [2, 3, 3]),
        surveyor=S.person(rng, "m"), phone=S.phone(rng),
        fir=S.numeric_code(rng, 6, [3, 3]),
        days=small(rng.choice([7, 10, 15])), **g)


sc_home_fire = Scenario(
    "home_insurance", "A household fire claim valued far too low",
    ["insurance", "amounts", "dates", "negation", "condition", "self-correction"],
    b_home_fire,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, घर में आग लगने का क्लेम लगाया था।",
              "{greet}, main {name} {g_bol}, ghar mein aag lagne ka claim lagaaya tha.",
              "{greet}, this is {name}; I had filed a claim for a fire at my house."),
            V("{greet}, {name} {g_bol} {locality} से, {insurer} से घर के बीमे की बात करनी थी।",
              "{greet}, {name} {g_bol} {locality} se, {insurer} se ghar ke beeme ki baat karni thi.",
              "{greet}, this is {name} from {locality}; I wanted to talk to {insurer} about house insurance."),
            V("{d1} को शॉर्ट सर्किट से आग लगी थी, और नुक़सान {loss} का हुआ।",
              "{d1} ko short circuit se aag lagi thi, aur nuksaan {loss} ka hua.",
              "On {d1} a short circuit caused a fire, and the loss came to {loss}."),
            V("{name} {g_bol}, पॉलिसी {policy} पर क्लेम बहुत कम आँका गया है।",
              "{name} {g_bol}, policy {policy} par claim bahut kam aanka gaya hai.",
              "This is {name}; the claim on policy {policy} has been assessed far too low."),
        ),
        L(
            V("पॉलिसी नंबर {policy} है, और घर {apt} में है।",
              "Policy number {policy} hai, aur ghar {apt} mein hai.",
              "The policy number is {policy}, and the house is in {apt}."),
            V("{apt} के फ़्लैट में रसोई और एक कमरा पूरा जल गया।",
              "{apt} ke flat mein rasoi aur ek kamra poora jal gaya.",
              "In the flat at {apt} the kitchen and one room burned completely."),
        ),
        L(
            V("नुक़सान {loss} का हुआ, पर आप {offered} दे रहे हैं।",
              "Nuksaan {loss} ka hua, par aap {offered} de rahe hain.",
              "The loss was {loss}, but you are offering {offered}."),
            V("आँकड़ा {offered} का नहीं, सॉरी, नुक़सान {loss} का है, {left} कम दिया जा रहा है।",
              "Aankda {offered} ka nahin, sorry, nuksaan {loss} ka hai, {left} kam diya ja raha hai.",
              "The figure is not {offered} — sorry, the loss is {loss}, and {left} less is being given."),
        ),
        OPT(
            V("फ़ायर ब्रिगेड की रिपोर्ट और {fir} नंबर की एफ़आईआर दोनों लगा दी थीं।",
              "Fire brigade ki report aur {fir} number ki FIR dono laga di theen.",
              "I attached both the fire brigade report and the FIR numbered {fir}."),
            V("एफ़आईआर {fir} तो {d1} को ही दर्ज हो गई थी, देर नहीं की।",
              "FIR {fir} to {d1} ko hi darj ho gayi thi, der nahin ki.",
              "FIR {fir} was registered on {d1} itself; there was no delay at all."),
        ),
        L(
            V("मैंने न कोई सामान बढ़ाकर लिखा, न कोई बिल बनवाया।",
              "Maine na koi saamaan badhaakar likha, na koi bill banvaaya.",
              "I did not inflate any item, nor did I have any bill fabricated."),
            V("न घर किराए पर था, न {policy} में कोई शर्त तोड़ी गई।",
              "Na ghar kiraaye par tha, na {policy} mein koi shart todi gayi.",
              "The house was not rented out, and no condition in {policy} was broken."),
        ),
        OPT(
            V("सर्वेयर {surveyor} जी {d2} को आए थे और फ़ोटो भी ले गए।",
              "Surveyor {surveyor} ji {d2} ko aaye the aur photo bhi le gaye.",
              "The surveyor, {surveyor}, came on {d2} and took photographs as well."),
            V("{surveyor} जी ने मौक़े पर कहा था कि पूरा {loss} बनता है।",
              "{surveyor} ji ne mauke par kaha tha ki poora {loss} banta hai.",
              "{surveyor} said on the spot that the full {loss} was justified."),
        ),
        OPT(
            V("जली हुई चीज़ें अब भी {apt} में वैसी ही पड़ी हैं, देख लीजिए।",
              "Jali hui cheezein ab bhi {apt} mein waisi hi padi hain, dekh lijiye.",
              "The burnt things are still lying in {apt} as they were; please come and see."),
            V("मरम्मत का काम {left} के बिना शुरू ही नहीं हो पा रहा।",
              "Marammat ka kaam {left} ke bina shuru hi nahin ho pa raha.",
              "The repair work cannot even begin without the {left}."),
        ),
        OPT(
            V("बच्चों के साथ किराए के कमरे में रह {g_raha} हूँ, {d1} से यही हाल है।",
              "Bachchon ke saath kiraaye ke kamre mein reh {g_raha} hoon, {d1} se yahi haal hai.",
              "I have been living in a rented room with the children; it has been so since {d1}."),
            V("प्रीमियम मैंने हर साल समय पर भरा है, एक बार भी देर नहीं की।",
              "Premium maine har saal samay par bhara hai, ek baar bhi der nahin ki.",
              "I have paid the premium on time every year; not once was I late."),
        ),
        L(
            V("अगर {days} दिन में पूरा {loss} पास नहीं हुआ, तो मैं लोकपाल {g_jaunga}।",
              "Agar {days} din mein poora {loss} paas nahin hua, to main lokpal {g_jaunga}.",
              "If the full {loss} is not approved within {days} days, I will go to the ombudsman."),
            V("{days} दिन में दोबारा सर्वे करवाइए, वरना मुझे आगे शिकायत करनी पड़ेगी।",
              "{days} din mein dobaara survey karvaaiye, warna mujhe aage shikaayat karni padegi.",
              "Please have a fresh survey done within {days} days, otherwise I will have to complain further."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि दोबारा सर्वे कब होगा।",
              "Kripya {phone} par bata dijiye ki dobaara survey kab hoga.",
              "Please tell me on {phone} when the fresh survey will take place."),
            V("{policy} का फ़ाइनल आकलन लिखित में {phone} पर भेजिए।",
              "{policy} ka final aakalan likhit mein {phone} par bhejiye.",
              "Please send the final assessment for {policy} in writing to {phone}."),
        ),
    ],
)


def b_reimburse(rng):
    name, g, _ = S.gendered(rng)
    bill = rng.randrange(20, 180) * 1000
    d1, d2 = S.two_dates(rng, 10, 45)
    return dict(
        name=name, insurer=S.pick(rng, E.INSURER), hospital=S.pick(rng, E.HOSPITAL),
        city=S.pick(rng, E.CITY), bill=num(bill), d1=d1, d2=d2,
        claim=S.numeric_code(rng, 8, [4, 4]),
        policy=S.alpha_code(rng, 3, 6, [3, 3, 3]),
        patient=S.person(rng, "f"), relation=S.pick(rng, E.RELATION_F),
        weeks=small(rng.randrange(3, 14)), phone=S.phone(rng),
        days=small(rng.choice([7, 10, 15])),
        bank=S.pick(rng, E.BANK), **g)


sc_reimburse = Scenario(
    "mediclaim_reimbursement", "A reimbursement claim that keeps being returned",
    ["insurance", "health", "documents", "negation", "condition", "self-correction"],
    b_reimburse,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, मेडिक्लेम का रीइंबर्समेंट अटका हुआ है।",
              "{greet}, main {name} {g_bol}, mediclaim ka reimbursement atka hua hai.",
              "{greet}, this is {name}; a mediclaim reimbursement is stuck."),
            V("{greet}, {name} {g_bol} {city} से, {insurer} से पैसा वापस नहीं मिल रहा।",
              "{greet}, {name} {g_bol} {city} se, {insurer} se paisa waapas nahin mil raha.",
              "{greet}, this is {name} from {city}; I am not getting the money back from {insurer}."),
            V("क्लेम नंबर {claim} पर {weeks} हफ़्ते से फ़ाइल घूम रही है।",
              "Claim number {claim} par {weeks} hafte se file ghoom rahi hai.",
              "The file on claim number {claim} has been going round for {weeks} weeks."),
            V("{name} {g_bol}, {hospital} का {bill} का बिल मैंने ख़ुद भरा था।",
              "{name} {g_bol}, {hospital} ka {bill} ka bill maine khud bhara tha.",
              "This is {name}; I paid the bill of {bill} at {hospital} myself."),
        ),
        L(
            V("मरीज़ मेरी {relation} {patient} थीं, {d1} को भर्ती हुई थीं।",
              "Mareez meri {relation} {patient} theen, {d1} ko bharti hui theen.",
              "The patient was my {relation}, {patient}, admitted on {d1}."),
            V("{patient} का इलाज {hospital} में {d1} से चला था।",
              "{patient} ka ilaaj {hospital} mein {d1} se chala tha.",
              "The treatment of {patient} ran at {hospital} from {d1}."),
        ),
        L(
            V("पॉलिसी {policy} है और बिल {bill} का बना था।",
              "Policy {policy} hai aur bill {bill} ka bana tha.",
              "The policy is {policy} and the bill came to {bill}."),
            V("रक़म {claim} की नहीं, सॉरी, क्लेम नंबर {claim} है और रक़म {bill}।",
              "Raqam {claim} ki nahin, sorry, claim number {claim} hai aur raqam {bill}.",
              "The amount is not {claim} — sorry, {claim} is the claim number and the amount is {bill}."),
        ),
        OPT(
            V("हर बार कोई न कोई नया काग़ज़ माँगा जाता है, {d2} को भी यही हुआ।",
              "Har baar koi na koi naya kaagaz maanga jaata hai, {d2} ko bhi yahi hua.",
              "Each time some new paper is asked for; the same happened on {d2}."),
            V("{d2} को मैंने ओरिजिनल बिल कूरियर से भेजे थे, रसीद मेरे पास है।",
              "{d2} ko maine original bill courier se bheje the, raseed mere paas hai.",
              "On {d2} I sent the original bills by courier, and I have the receipt."),
        ),
        L(
            V("मैंने कोई काग़ज़ रोका नहीं, सब कुछ {d2} तक भेज {g_chuka} हूँ।",
              "Maine koi kaagaz roka nahin, sab kuch {d2} tak bhej {g_chuka} hoon.",
              "I have held back no paper; I had sent everything by {d2}."),
            V("न {patient} की कोई पुरानी बीमारी छिपाई, न {policy} में कुछ ग़लत भरा।",
              "Na {patient} ki koi purani beemaari chhupaayi, na {policy} mein kuch galat bhara.",
              "I hid no earlier illness of {patient}, nor filled anything wrongly in {policy}."),
        ),
        OPT(
            V("{hospital} से भी {d2} को मेल करवा {g_chuka} हूँ, वो भी भेज चुके हैं।",
              "{hospital} se bhi {d2} ko mail karva {g_chuka} hoon, wo bhi bhej chuke hain.",
              "I also had {hospital} send an email on {d2}, and they have sent it too."),
            V("आपके पोर्टल पर {claim} का स्टेटस अब भी डॉक्यूमेंट पेंडिंग दिख रहा है।",
              "Aapke portal par {claim} ka status ab bhi document pending dikh raha hai.",
              "On your portal the status of {claim} still shows as documents pending."),
        ),
        OPT(
            V("पैसा {bank} वाले खाते में आना है, डिटेल {d2} को दे {g_chuka} हूँ।",
              "Paisa {bank} waale khaate mein aana hai, detail {d2} ko de {g_chuka} hoon.",
              "The money has to come into the {bank} account; I gave the details on {d2}."),
            V("{bill} उधार लेकर भरा था, अब वो उधार चुकाना है।",
              "{bill} udhaar lekar bhara tha, ab wo udhaar chukaana hai.",
              "I paid the {bill} with borrowed money, and now that loan has to be repaid."),
        ),
        OPT(
            V("अगर कोई काग़ज़ अब भी बाक़ी है तो एक बार में पूरी लिस्ट बता दीजिए।",
              "Agar koi kaagaz ab bhi baaki hai to ek baar mein poori list bata dijiye.",
              "If any paper is still pending, please give me the whole list at one go."),
            V("{weeks} हफ़्ते में तीन बार फ़ाइल लौटाई जा चुकी है।",
              "{weeks} hafte mein teen baar file lautaayi ja chuki hai.",
              "In {weeks} weeks the file has been sent back three times."),
        ),
        L(
            V("अगर {days} दिन में {bill} नहीं आया, तो मैं लिखित शिकायत {g_karunga}।",
              "Agar {days} din mein {bill} nahin aaya, to main likhit shikaayat {g_karunga}.",
              "If the {bill} does not come within {days} days, I will file a written complaint."),
            V("{days} दिन में {claim} निपटाइए, वरना मुझे लोकपाल के पास जाना पड़ेगा।",
              "{days} din mein {claim} niptaaiye, warna mujhe lokpal ke paas jaana padega.",
              "Please settle {claim} within {days} days, otherwise I will have to go to the ombudsman."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {claim} पर अब क्या बाक़ी है।",
              "Kripya {phone} par bata dijiye ki {claim} par ab kya baaki hai.",
              "Please tell me on {phone} what is still pending on {claim}."),
            V("फ़ैसला जो भी हो, {phone} पर लिखित में भेज दीजिए।",
              "Faisla jo bhi ho, {phone} par likhit mein bhej dijiye.",
              "Whatever the decision, please send it in writing to {phone}."),
        ),
    ],
)


def b_transfer(rng):
    name, g, _ = S.gendered(rng)
    d1, d2 = S.two_dates(rng, 10, 40)
    return dict(
        name=name, insurer=S.pick(rng, E.INSURER), city=S.pick(rng, E.CITY),
        father=S.person(rng, "m"), d1=d1, d2=d2,
        policy=S.alpha_code(rng, 2, 7, [2, 3, 4]),
        sum_assured=num(rng.randrange(3, 30) * 100000),
        premium=num(rng.randrange(5, 40) * 1000),
        months=small(rng.randrange(2, 13)), phone=S.phone(rng),
        days=small(rng.choice([7, 10, 15])),
        bank=S.pick(rng, E.BANK), nominee=S.person(rng, "f"), **g)


sc_transfer = Scenario(
    "policy_transfer", "A policy that will not move into the heir's name",
    ["insurance", "documents", "dates", "negation", "condition", "self-correction"],
    b_transfer,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, पॉलिसी मेरे नाम ट्रांसफ़र नहीं हो रही।",
              "{greet}, main {name} {g_bol}, policy mere naam transfer nahin ho rahi.",
              "{greet}, this is {name}; a policy is not being transferred into my name."),
            V("{greet}, {name} {g_bol} {city} से, {insurer} में नाम बदलवाना है।",
              "{greet}, {name} {g_bol} {city} se, {insurer} mein naam badalvaana hai.",
              "{greet}, this is {name} from {city}; I need a name changed at {insurer}."),
            V("पॉलिसी {policy} {father} जी के नाम थी, उनका देहांत {d1} को हो गया।",
              "Policy {policy} {father} ji ke naam thi, unka dehaant {d1} ko ho gaya.",
              "Policy {policy} was in the name of {father}, who passed away on {d1}."),
            V("{name} {g_bol}, {months} महीने से एक ही फ़ाइल पर चक्कर लगा {g_raha} हूँ।",
              "{name} {g_bol}, {months} mahine se ek hi file par chakkar laga {g_raha} hoon.",
              "This is {name}; I have been going round over one file for {months} months."),
        ),
        L(
            V("पॉलिसी नंबर {policy} है, और बीमा रक़म {sum_assured} की है।",
              "Policy number {policy} hai, aur beema raqam {sum_assured} ki hai.",
              "The policy number is {policy}, and the sum assured is {sum_assured}."),
            V("{policy} पर हर साल {premium} का प्रीमियम जाता रहा है।",
              "{policy} par har saal {premium} ka premium jaata raha hai.",
              "A premium of {premium} has been going every year on {policy}."),
        ),
        L(
            V("मैंने {d2} को मृत्यु प्रमाण पत्र और वारिसान दोनों जमा कर दिए थे।",
              "Maine {d2} ko mrityu pramaan patra aur waarisaan dono jama kar diye the.",
              "On {d2} I submitted both the death certificate and the succession papers."),
            V("काग़ज़ {d1} को नहीं, सॉरी, {d2} को जमा किए थे, रसीद भी ली थी।",
              "Kaagaz {d1} ko nahin, sorry, {d2} ko jama kiye the, raseed bhi li thi.",
              "The papers were submitted not on {d1} — sorry, on {d2} — and I took a receipt."),
        ),
        OPT(
            V("नॉमिनी में {nominee} का नाम है, उन्हें भी कोई आपत्ति नहीं है।",
              "Nominee mein {nominee} ka naam hai, unhein bhi koi aapatti nahin hai.",
              "The nominee is {nominee}, and she has no objection either."),
            V("{nominee} ने भी {d2} को अपना सहमति पत्र दे दिया था।",
              "{nominee} ne bhi {d2} ko apna sehmati patra de diya tha.",
              "{nominee} also gave her letter of consent on {d2}."),
        ),
        L(
            V("मैंने कोई प्रीमियम छोड़ा नहीं, {d1} तक सब भरा हुआ था।",
              "Maine koi premium chhoda nahin, {d1} tak sab bhara hua tha.",
              "I have missed no premium; everything was paid up to {d1}."),
            V("न {policy} पर कोई लोन है, न कोई दूसरा दावेदार सामने आया है।",
              "Na {policy} par koi loan hai, na koi doosra daavedaar saamne aaya hai.",
              "There is no loan on {policy}, and no other claimant has come forward."),
        ),
        OPT(
            V("हर बार कहा जाता है कि फ़ाइल हेड ऑफ़िस भेजी गई है।",
              "Har baar kaha jaata hai ki file head office bheji gayi hai.",
              "Each time I am told the file has been sent to the head office."),
            V("{months} महीने में चार बार ऑफ़िस जा {g_chuka} हूँ, नतीजा कुछ नहीं।",
              "{months} mahine mein chaar baar office ja {g_chuka} hoon, nateeja kuch nahin.",
              "In {months} months I have been to the office four times, with no result."),
        ),
        OPT(
            V("प्रीमियम की अगली किश्त {premium} की है, वो कौन भरेगा?",
              "Premium ki agli kisht {premium} ki hai, wo kaun bharega?",
              "The next premium instalment is {premium} — who is to pay that?"),
            V("पैसा {bank} वाले खाते में ही आना है, जो {name} के नाम पर है।",
              "Paisa {bank} waale khaate mein hi aana hai, jo {name} ke naam par hai.",
              "The money must come into the {bank} account, which is in the name of {name}."),
        ),
        OPT(
            V("अगर कोई और काग़ज़ चाहिए तो {phone} पर एक बार में बता दीजिए।",
              "Agar koi aur kaagaz chaahiye to {phone} par ek baar mein bata dijiye.",
              "If any other paper is needed, tell me on {phone} all at once."),
            V("{sum_assured} की पॉलिसी ऐसे लटकती रहे, ये ठीक नहीं है।",
              "{sum_assured} ki policy aise latakti rahe, ye theek nahin hai.",
              "For a policy of {sum_assured} to hang like this is not right."),
        ),
        L(
            V("अगर {days} दिन में नाम नहीं चढ़ा, तो मैं लोकपाल को लिख {g_dunga}।",
              "Agar {days} din mein naam nahin chadha, to main lokpal ko likh {g_dunga}.",
              "If the name is not entered within {days} days, I will write to the ombudsman."),
            V("{days} दिन में {policy} मेरे नाम कीजिए, वरना आगे जाना पड़ेगा।",
              "{days} din mein {policy} mere naam kijiye, warna aage jaana padega.",
              "Please put {policy} in my name within {days} days, otherwise I will have to take it further."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि फ़ाइल अब कहाँ तक पहुँची है।",
              "Kripya {phone} par bata dijiye ki file ab kahaan tak pahunchi hai.",
              "Please tell me on {phone} how far the file has got."),
            V("{policy} का नया लेटर {phone} पर भेज दीजिए, तभी मैं आगे बढ़ूँ।",
              "{policy} ka naya letter {phone} par bhej dijiye, tabhi main aage badhoon.",
              "Please send the new letter for {policy} to {phone}; only then can I proceed."),
        ),
    ],
)


def b_misselling(rng):
    name, g, _ = S.gendered(rng)
    paid = rng.randrange(20, 200) * 1000
    told = rng.choice([3, 5])
    actual = told + rng.choice([5, 10, 12])
    d1, d2 = S.two_dates(rng, 15, 50)
    return dict(
        name=name, insurer=S.pick(rng, E.INSURER), city=S.pick(rng, E.CITY),
        agent=S.person(rng, "m"), paid=num(paid), told=small(told),
        actual=small(actual), d1=d1, d2=d2,
        policy=S.alpha_code(rng, 2, 7, [2, 3, 4]),
        premium=num(rng.randrange(10, 80) * 1000), phone=S.phone(rng),
        days=small(rng.choice([5, 7, 10])),
        bank=S.pick(rng, E.BANK), age=small(rng.randrange(55, 78)), **g)


sc_misselling = Scenario(
    "agent_misselling", "A policy sold on terms that turned out to be different",
    ["insurance", "amounts", "numbers", "negation", "condition", "self-correction"],
    b_misselling,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, मुझे पॉलिसी ग़लत बताकर बेची गई है।",
              "{greet}, main {name} {g_bol}, mujhe policy galat bataakar bechi gayi hai.",
              "{greet}, this is {name}; a policy was sold to me on wrong information."),
            V("{greet}, {name} {g_bol} {city} से, {insurer} के एजेंट की शिकायत करनी है।",
              "{greet}, {name} {g_bol} {city} se, {insurer} ke agent ki shikaayat karni hai.",
              "{greet}, this is {name} from {city}; I want to complain about an agent of {insurer}."),
            V("एजेंट {agent} ने कहा था {told} साल भरना है, अब {actual} साल बताया जा रहा है।",
              "Agent {agent} ne kaha tha {told} saal bharna hai, ab {actual} saal bataaya ja raha hai.",
              "The agent {agent} said it had to be paid for {told} years; now I am told {actual} years."),
            V("{name} {g_bol}, पॉलिसी {policy} की शर्तें वो नहीं निकलीं जो बताई गई थीं।",
              "{name} {g_bol}, policy {policy} ki shartein wo nahin nikleen jo bataayi gayi theen.",
              "This is {name}; the terms of policy {policy} turned out not to be what I was told."),
        ),
        L(
            V("पॉलिसी नंबर {policy} है, और {d1} को ली गई थी।",
              "Policy number {policy} hai, aur {d1} ko li gayi thi.",
              "The policy number is {policy}, taken on {d1}."),
            V("{d1} को {agent} जी घर आए थे और बैंक की स्कीम बताकर फ़ॉर्म भरवाया था।",
              "{d1} ko {agent} ji ghar aaye the aur bank ki scheme bataakar form bharvaaya tha.",
              "On {d1} {agent} came home, called it a bank scheme and got the form filled in."),
        ),
        L(
            V("मैं {paid} भर {g_chuka} हूँ, और अब हर साल {premium} माँगा जा रहा है।",
              "Main {paid} bhar {g_chuka} hoon, aur ab har saal {premium} maanga ja raha hai.",
              "I have paid {paid}, and now {premium} is being asked for every year."),
            V("रक़म {premium} की नहीं, सॉरी, अब तक {paid} जा चुके हैं कुल मिलाकर।",
              "Raqam {premium} ki nahin, sorry, ab tak {paid} ja chuke hain kul milaakar.",
              "The amount is not {premium} — sorry, {paid} has gone in all so far."),
        ),
        OPT(
            V("मुझे बताया गया था कि ये {bank} की जमा योजना है, बीमा नहीं।",
              "Mujhe bataaya gaya tha ki ye {bank} ki jama yojna hai, beema nahin.",
              "I was told this was a deposit scheme of {bank}, not an insurance policy."),
            V("{agent} जी ने {d1} को कोई शर्त पढ़कर नहीं सुनाई थी।",
              "{agent} ji ne {d1} ko koi shart padhkar nahin sunaayi thi.",
              "{agent} did not read out a single condition to me on {d1}."),
        ),
        L(
            V("मैंने फ़ॉर्म ख़ुद नहीं भरा, सिर्फ़ जहाँ कहा गया वहाँ दस्तख़त किए।",
              "Maine form khud nahin bhara, sirf jahaan kaha gaya wahaan dastakhat kiye.",
              "I did not fill in the form myself; I only signed where I was told to."),
            V("न मुझे {policy} की कॉपी दी गई, न {actual} साल की बात बताई गई।",
              "Na mujhe {policy} ki copy di gayi, na {actual} saal ki baat bataayi gayi.",
              "I was given no copy of {policy}, nor was the matter of {actual} years mentioned."),
        ),
        OPT(
            V("मेरी उम्र {age} साल है, इतने साल प्रीमियम भरना मुमकिन नहीं।",
              "Meri umar {age} saal hai, itne saal premium bharna mumkin nahin.",
              "I am {age} years old; paying the premium for that many years is not possible."),
            V("{age} की उम्र में {premium} हर साल कहाँ से लाऊँ, यही सवाल है।",
              "{age} ki umar mein {premium} har saal kahaan se laaoon, yahi sawaal hai.",
              "At {age}, where am I to find {premium} every year — that is the question."),
        ),
        OPT(
            V("{d2} को ब्रांच में शिकायत दी थी, पर कोई जवाब नहीं आया।",
              "{d2} ko branch mein shikaayat di thi, par koi jawaab nahin aaya.",
              "I gave a complaint at the branch on {d2}, but no reply came."),
            V("फ़्री लुक पीरियड की बात भी {d1} को किसी ने नहीं बताई।",
              "Free look period ki baat bhi {d1} ko kisi ne nahin bataayi.",
              "Nobody mentioned the free-look period to me on {d1} either."),
        ),
        OPT(
            V("मुझे पॉलिसी नहीं चाहिए, {paid} वापस चाहिए, यही माँग है।",
              "Mujhe policy nahin chaahiye, {paid} waapas chaahiye, yahi maang hai.",
              "I do not want the policy; I want the {paid} back — that is my demand."),
            V("अगर {told} साल वाली शर्त लिखित में दे दें, तो मैं चला {g_lunga}।",
              "Agar {told} saal waali shart likhit mein de dein, to main chala {g_lunga}.",
              "If you give the {told}-year condition in writing, I will carry on with it."),
        ),
        L(
            V("अगर {days} दिन में फ़ैसला नहीं हुआ, तो मैं लोकपाल के पास {g_jaunga}।",
              "Agar {days} din mein faisla nahin hua, to main lokpal ke paas {g_jaunga}.",
              "If no decision is made within {days} days, I will go to the ombudsman."),
            V("{days} दिन में {paid} लौटाइए, वरना मुझे आगे शिकायत करनी पड़ेगी।",
              "{days} din mein {paid} lautaaiye, warna mujhe aage shikaayat karni padegi.",
              "Please return the {paid} within {days} days, otherwise I will have to complain further."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {policy} पर क्या फ़ैसला हुआ।",
              "Kripya {phone} par bata dijiye ki {policy} par kya faisla hua.",
              "Please tell me on {phone} what has been decided on {policy}."),
            V("{agent} जी से भी पूछ लीजिए, उन्होंने {d1} को क्या-क्या कहा था।",
              "{agent} ji se bhi pooch lijiye, unhone {d1} ko kya-kya kaha tha.",
              "Please also ask {agent} what exactly he said on {d1}."),
        ),
    ],
)


def b_claimdocs(rng):
    name, g, _ = S.gendered(rng)
    amt = rng.randrange(15, 150) * 1000
    d1, d2 = S.two_dates(rng, 10, 40)
    return dict(
        name=name, insurer=S.pick(rng, E.INSURER), city=S.pick(rng, E.CITY),
        amt=num(amt), d1=d1, d2=d2,
        claim=S.alpha_code(rng, 2, 8, [2, 4, 4]),
        policy=S.alpha_code(rng, 2, 6, [2, 3, 3]),
        weeks=small(rng.randrange(2, 12)), phone=S.phone(rng),
        days=small(rng.choice([5, 7, 10])),
        officer=S.person(rng), garage=S.pick(rng, E.SHOP),
        times=small(rng.randrange(2, 7)), **g)


sc_claimdocs = Scenario(
    "claim_documents", "A claim returned again and again for papers",
    ["insurance", "documents", "dates", "negation", "condition", "self-correction"],
    b_claimdocs,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, क्लेम की फ़ाइल बार-बार लौटाई जा रही है।",
              "{greet}, main {name} {g_bol}, claim ki file baar-baar lautaayi ja rahi hai.",
              "{greet}, this is {name}; a claim file is being sent back again and again."),
            V("{greet}, {name} {g_bol} {city} से, {insurer} में मेरा क्लेम फँसा हुआ है।",
              "{greet}, {name} {g_bol} {city} se, {insurer} mein mera claim phansa hua hai.",
              "{greet}, this is {name} from {city}; my claim at {insurer} is stuck."),
            V("क्लेम {claim} पर {times} बार काग़ज़ माँगे जा चुके हैं।",
              "Claim {claim} par {times} baar kaagaz maange ja chuke hain.",
              "Papers have been asked for {times} times on claim {claim}."),
            V("{name} {g_bol}, {amt} का क्लेम {weeks} हफ़्ते से पेंडिंग है।",
              "{name} {g_bol}, {amt} ka claim {weeks} hafte se pending hai.",
              "This is {name}; a claim of {amt} has been pending for {weeks} weeks."),
        ),
        L(
            V("पॉलिसी {policy} है और क्लेम नंबर {claim}।",
              "Policy {policy} hai aur claim number {claim}.",
              "The policy is {policy} and the claim number is {claim}."),
            V("क्लेम {d1} को दायर किया था, रक़म {amt} की है।",
              "Claim {d1} ko daayar kiya tha, raqam {amt} ki hai.",
              "The claim was filed on {d1}, for an amount of {amt}."),
        ),
        L(
            V("हर बार एक नया काग़ज़ माँगा जाता है, पिछली बार {d2} को माँगा गया।",
              "Har baar ek naya kaagaz maanga jaata hai, pichhli baar {d2} ko maanga gaya.",
              "A new paper is asked for each time; the last time was on {d2}."),
            V("{times} बार नहीं, सॉरी, {times} बार ही फ़ाइल लौट चुकी है अब तक।",
              "{times} baar nahin, sorry, {times} baar hi file laut chuki hai ab tak.",
              "Not {times} times — sorry, the file has come back exactly {times} times so far."),
        ),
        OPT(
            V("{garage} से भी सारे बिल {d2} को ही भिजवा {g_chuka} हूँ।",
              "{garage} se bhi saare bill {d2} ko hi bhijva {g_chuka} hoon.",
              "I also had all the bills sent from {garage} on {d2}."),
            V("ओरिजिनल काग़ज़ आपके ऑफ़िस में {d1} से पड़े हैं।",
              "Original kaagaz aapke office mein {d1} se pade hain.",
              "The original papers have been lying at your office since {d1}."),
        ),
        L(
            V("मैंने कोई काग़ज़ छिपाया नहीं, जो माँगा वो उसी हफ़्ते दिया।",
              "Maine koi kaagaz chhupaaya nahin, jo maanga wo usi hafte diya.",
              "I have hidden no paper; whatever was asked for, I gave the same week."),
            V("न {claim} में कोई जानकारी ग़लत है, न {policy} में कोई चूक हुई।",
              "Na {claim} mein koi jaankaari galat hai, na {policy} mein koi chook hui.",
              "No information in {claim} is wrong, and no lapse occurred in {policy}."),
        ),
        OPT(
            V("अधिकारी {officer} जी से {d2} को बात हुई थी, उन्होंने देखने को कहा था।",
              "Adhikaari {officer} ji se {d2} ko baat hui thi, unhone dekhne ko kaha tha.",
              "I spoke to the officer, {officer}, on {d2}, and was told it would be looked at."),
            V("{officer} जी ने {d2} को ही कहा था कि अब कुछ बाक़ी नहीं है।",
              "{officer} ji ne {d2} ko hi kaha tha ki ab kuch baaki nahin hai.",
              "{officer} said on {d2} itself that nothing more was pending."),
        ),
        OPT(
            V("मुझे एक बार में पूरी लिस्ट चाहिए कि कौन-कौन से काग़ज़ बाक़ी हैं।",
              "Mujhe ek baar mein poori list chaahiye ki kaun-kaun se kaagaz baaki hain.",
              "I want the full list at one go of exactly which papers are pending."),
            V("हर बार {weeks} हफ़्ते निकल जाते हैं, और फ़ाइल वहीं की वहीं रहती है।",
              "Har baar {weeks} hafte nikal jaate hain, aur file wahin ki wahin rehti hai.",
              "Each time {weeks} weeks go by and the file stays exactly where it was."),
        ),
        OPT(
            V("{amt} के भरोसे काम रुका हुआ है, {garage} भी पैसा माँग रहा है।",
              "{amt} ke bharose kaam ruka hua hai, {garage} bhi paisa maang raha hai.",
              "The work is held up waiting for the {amt}, and {garage} is asking for money too."),
            V("अगर क्लेम बनता ही नहीं तो साफ़ लिखकर दे दीजिए, मैं मान {g_lunga}।",
              "Agar claim banta hi nahin to saaf likhkar de dijiye, main maan {g_lunga}.",
              "If the claim does not stand at all, say so plainly in writing and I will accept it."),
        ),
        L(
            V("अगर {days} दिन में {claim} नहीं निपटा, तो मैं लोकपाल के पास {g_jaunga}।",
              "Agar {days} din mein {claim} nahin nipta, to main lokpal ke paas {g_jaunga}.",
              "If {claim} is not settled within {days} days, I will go to the ombudsman."),
            V("{days} दिन में फ़ैसला दीजिए, वरना मुझे उपभोक्ता फ़ोरम जाना पड़ेगा।",
              "{days} din mein faisla dijiye, warna mujhe upbhokta forum jaana padega.",
              "Please decide within {days} days, otherwise I will have to go to the consumer forum."),
        ),
        L(
            V("कृपया {phone} पर पूरी लिस्ट भेज दीजिए, मैं एक साथ जमा कर {g_dunga}।",
              "Kripya {phone} par poori list bhej dijiye, main ek saath jama kar {g_dunga}.",
              "Please send the full list to {phone} and I will submit everything together."),
            V("{claim} का स्टेटस {phone} पर अपडेट करवा दीजिए।",
              "{claim} ka status {phone} par update karva dijiye.",
              "Please have the status of {claim} updated to {phone}."),
        ),
    ],
)


SCENARIOS = [sc_travel_ins, sc_home_fire, sc_reimburse, sc_transfer,
             sc_misselling, sc_claimdocs]
