# Insurance claims and policies.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import digits, num, percent, small


# --------------------------------------------------------------------------
# A crop insurance claim settled for less than it should be
# --------------------------------------------------------------------------

def b_crop(rng):
    name, g, _ = S.gendered(rng)
    sown = rng.randrange(4, 15)
    damaged = rng.randrange(2, sown)
    expected = rng.randrange(8, 25) * 10000
    paid = int(expected * rng.choice([0.3, 0.35, 0.4, 0.5]) // 1000) * 1000
    d1, d2 = S.two_dates(rng, 5, 20)
    return dict(
        name=name, village=S.pick(rng, E.VILLAGE), insurer=S.pick(rng, E.INSURER),
        crop=S.pick(rng, E.CROP), sown=small(sown), damaged=small(damaged),
        expected=num(expected), paid=num(paid), d1=d1, d2=d2,
        policy=S.alpha_code(rng, 2, 6, [2, 3, 3]),
        patwari=S.person(rng, "m"), wife=S.person(rng, "f"),
        bank=S.pick(rng, E.BANK), phone=S.phone(rng),
        days=small(rng.choice([7, 10, 15])), **g)


sc_crop = Scenario(
    "crop_insurance", "A crop insurance claim paid short",
    ["insurance", "rural", "amounts", "negation", "condition", "self-correction"],
    b_crop,
    [
        L(
            V("{greet}, मैं {village} गाँव से {name} {g_bol}।",
              "{greet}, main {village} gaanv se {name} {g_bol}.",
              "{greet}, this is {name} from {village} village."),
            V("{greet}, {name} {g_bol} {village} से, फ़सल बीमा के बारे में बात करनी थी।",
              "{greet}, {name} {g_bol} {village} se, fasal beema ke baare mein baat karni thi.",
              "{greet}, this is {name} from {village}; I wanted to talk about crop insurance."),
        ),
        L(
            V("मैंने {sown} एकड़ में {crop} बोई थी, और {damaged} एकड़ की फ़सल ख़राब हो गई।",
              "Maine {sown} ekad mein {crop} boyi thi, aur {damaged} ekad ki fasal kharaab ho gayi.",
              "I had sown {crop} on {sown} acres, and the crop on {damaged} acres was ruined."),
            V("{crop} {sown} एकड़ में लगाई थी, बारिश में {damaged} एकड़ बिल्कुल बैठ गई।",
              "{crop} {sown} ekad mein lagaayi thi, baarish mein {damaged} ekad bilkul baith gayi.",
              "I had planted {crop} on {sown} acres, and in the rain {damaged} acres were completely flattened."),
        ),
        L(
            V("पटवारी {patwari} जी ने {d1} को सर्वे भी कर दिया था।",
              "Patwari {patwari} ji ne {d1} ko survey bhi kar diya tha.",
              "The patwari, {patwari}, had done the survey on {d1} as well."),
            V("{d1} को सर्वे हुआ था, {patwari} जी ख़ुद खेत पर आए थे।",
              "{d1} ko survey hua tha, {patwari} ji khud khet par aaye the.",
              "The survey was done on {d1}; {patwari} came to the field himself."),
        ),
        L(
            V("पॉलिसी नंबर है {policy}, {insurer} की पॉलिसी है।",
              "Policy number hai {policy}, {insurer} ki policy hai.",
              "The policy number is {policy}; it is an {insurer} policy."),
            V("{insurer} में मेरी पॉलिसी है, नंबर {policy}।",
              "{insurer} mein meri policy hai, number {policy}.",
              "My policy is with {insurer}, number {policy}."),
        ),
        L(
            V("मुझे बताया गया था कि क्लेम {expected} का बनेगा, पर पोर्टल पर {paid} दिख रहा है।",
              "Mujhe bataaya gaya tha ki claim {expected} ka banega, par portal par {paid} dikh raha hai.",
              "I was told the claim would come to {expected}, but the portal shows {paid}."),
            V("क्लेम {expected} का था, सॉरी, {expected} बताया गया था, और मिला सिर्फ़ {paid}।",
              "Claim {expected} ka tha, sorry, {expected} bataaya gaya tha, aur mila sirf {paid}.",
              "The claim was {expected} — sorry, I was told {expected}, and only {paid} has come."),
        ),
        OPT(
            V("पैसा {bank} वाले खाते में आना है, जो मेरे नाम पर है, {wife} के नाम पर नहीं।",
              "Paisa {bank} waale khaate mein aana hai, jo mere naam par hai, {wife} ke naam par nahin.",
              "The money has to come into the account at {bank} which is in my name, not in the name of {wife}."),
            V("बैंक खाता {bank} में है और उसमें नाम {name} ही लिखा है।",
              "Bank khaata {bank} mein hai aur usmein naam {name} hi likha hai.",
              "The bank account is at {bank} and the name on it is {name}."),
        ),
        OPT(
            V("मैंने प्रीमियम समय पर भरा था, {d1} तक एक भी किश्त बाक़ी नहीं थी।",
              "Maine premium samay par bhara tha, {d1} tak ek bhi kisht baaki nahin thi.",
              "I had paid the premium on time; up to {d1} not a single instalment was pending."),
            V("न मैंने कोई काग़ज़ देर से दिया, न सर्वे में कोई आपत्ति लगी थी {d1} को।",
              "Na maine koi kaagaz der se diya, na survey mein koi aapatti lagi thi {d1} ko.",
              "I did not submit any paper late, and no objection was raised in the survey on {d1} either."),
        ),
        OPT(
            V("{d2} को मैंने तहसील में भी अर्ज़ी दी थी, पर जवाब नहीं आया।",
              "{d2} ko maine tehseel mein bhi arzi di thi, par jawaab nahin aaya.",
              "On {d2} I also submitted an application at the tehsil office, but no reply came."),
            V("अगले सीज़न की बुवाई सिर पर है, {expected} के बिना बीज कहाँ से लूँ?",
              "Agle season ki buvaai sir par hai, {expected} ke bina beej kahaan se loon?",
              "The next season's sowing is upon me; without the {expected} where do I buy seed from?"),
        ),
        L(
            V("अगर {days} दिन में {expected} नहीं आया, तो मैं कृषि अधिकारी से {g_milunga}।",
              "Agar {days} din mein {expected} nahin aaya, to main krishi adhikaari se {g_milunga}.",
              "If the {expected} does not come within {days} days, I will go and meet the agriculture officer."),
            V("{days} दिन में {policy} का हिसाब ठीक कीजिए, वरना मुझे शिकायत दर्ज करवानी पड़ेगी।",
              "{days} din mein {policy} ka hisaab theek kijiye, warna mujhe shikaayat darj karvaani padegi.",
              "Please correct the calculation on {policy} within {days} days, otherwise I will have to register a complaint."),
        ),
        L(
            V("{policy} पर ये ग़लती आपकी तरफ़ से है, या मुझे दोबारा फ़ॉर्म भरना पड़ेगा?",
              "{policy} par ye galati aapki taraf se hai, ya mujhe dobaara form bharna padega?",
              "Is this mistake on {policy} from your side, or will I have to fill in the form again?"),
            V("मुझे {phone} पर बता दीजिए कि बाक़ी रक़म कब तक आएगी।",
              "Mujhe {phone} par bata dijiye ki baaki raqam kab tak aayegi.",
              "Please tell me on {phone} by when the remaining amount will come."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A cashless hospital claim that was refused
# --------------------------------------------------------------------------

def b_health_claim(rng):
    name, g, _ = S.gendered(rng)
    bill = rng.randrange(40, 320) * 1000
    approved = int(bill * rng.choice([0.3, 0.4, 0.5]) // 1000) * 1000
    cover_lakh = rng.choice([3, 5, 7, 10])
    d1, d2 = S.two_dates(rng, 2, 10)
    return dict(
        name=name, insurer=S.pick(rng, E.INSURER),
        hospital=S.pick(rng, E.HOSPITAL), dept=S.pick(rng, E.DEPARTMENT),
        patient=S.person(rng, "m"), relation=S.pick(rng, E.RELATION_M),
        bill=num(bill), approved=num(approved), cover=num(cover_lakh * 100000),
        d1=d1, d2=d2, policy=S.alpha_code(rng, 3, 6, [3, 3, 3]),
        claim=S.numeric_code(rng, 8, [4, 4]), phone=S.phone(rng),
        days=small(rng.choice([3, 5, 7])),
        age=small(rng.randrange(45, 82)), **g)


sc_health_claim = Scenario(
    "health_claim", "A cashless hospital claim refused",
    ["insurance", "health", "amounts", "negation", "condition", "self-correction"],
    b_health_claim,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, {insurer} की हेल्थ पॉलिसी के बारे में बात करनी है।",
              "{greet}, main {name} {g_bol}, {insurer} ki health policy ke baare mein baat karni hai.",
              "{greet}, this is {name}; I need to talk about a health policy from {insurer}."),
            V("{greet}, {name} {g_bol}, {hospital} में कैशलेस क्लेम मना कर दिया गया है।",
              "{greet}, {name} {g_bol}, {hospital} mein cashless claim mana kar diya gaya hai.",
              "{greet}, this is {name}; a cashless claim has been refused at {hospital}."),
        ),
        L(
            V("मरीज़ मेरे {relation} हैं, नाम {patient}, उम्र {age} साल।",
              "Mareez mere {relation} hain, naam {patient}, umar {age} saal.",
              "The patient is my {relation}, {patient}, aged {age}."),
            V("{patient} को {d1} को भर्ती करवाया था, {dept} में।",
              "{patient} ko {d1} ko bharti karvaaya tha, {dept} mein.",
              "I had {patient} admitted on {d1}, in {dept}."),
        ),
        L(
            V("पॉलिसी नंबर {policy} है और कवर {cover} का है।",
              "Policy number {policy} hai aur cover {cover} ka hai.",
              "The policy number is {policy} and the cover is {cover}."),
            V("{policy} नंबर की पॉलिसी है, {cover} तक का कवर लिखा है उसमें।",
              "{policy} number ki policy hai, {cover} tak ka cover likha hai usmein.",
              "The policy number is {policy}, and it says cover up to {cover}."),
        ),
        L(
            V("अस्पताल का बिल {bill} बना, पर आपने सिर्फ़ {approved} अप्रूव किया।",
              "Aspataal ka bill {bill} bana, par aapne sirf {approved} approve kiya.",
              "The hospital bill came to {bill}, but you approved only {approved}."),
            V("बिल {approved} का नहीं, {bill} का है, और बाक़ी पैसा मुझे जेब से देना पड़ा।",
              "Bill {approved} ka nahin, {bill} ka hai, aur baaki paisa mujhe jeb se dena pada.",
              "The bill is not {approved}, it is {bill}, and I had to pay the rest out of my own pocket."),
        ),
        L(
            V("क्लेम नंबर {claim} है, जो {d2} को जनरेट हुआ था।",
              "Claim number {claim} hai, jo {d2} ko generate hua tha.",
              "The claim number is {claim}, which was generated on {d2}."),
            V("क्लेम आईडी नहीं, सॉरी, क्लेम नंबर {claim} है, {d2} वाला।",
              "Claim ID nahin, sorry, claim number {claim} hai, {d2} waala.",
              "Not the claim ID — sorry, the claim number is {claim}, the one from {d2}."),
        ),
        OPT(
            V("{patient} को पहले से कोई बीमारी नहीं थी, सारी रिपोर्ट {hospital} में हैं।",
              "{patient} ko pehle se koi beemaari nahin thi, saari report {hospital} mein hain.",
              "{patient} had no pre-existing illness; all the reports are at {hospital}."),
            V("न पॉलिसी लैप्स हुई थी, न प्रीमियम बाक़ी था, {d1} तक सब भरा हुआ था।",
              "Na policy lapse hui thi, na premium baaki tha, {d1} tak sab bhara hua tha.",
              "The policy had not lapsed and no premium was pending; everything was paid up to {d1}."),
        ),
        OPT(
            V("{hospital} आपके नेटवर्क में है, ये आपकी ही लिस्ट में लिखा है।",
              "{hospital} aapke network mein hai, ye aapki hi list mein likha hai.",
              "{hospital} is in your network; it says so in your own list."),
            V("डिस्चार्ज {d2} को हुआ और तब तक {bill} पूरा जमा करना पड़ा।",
              "Discharge {d2} ko hua aur tab tak {bill} poora jama karna pada.",
              "The discharge was on {d2}, and by then the whole {bill} had to be deposited."),
        ),
        OPT(
            V("आपके टीपीए ने फ़ोन पर कहा था कि {cover} तक कोई दिक़्क़त नहीं है।",
              "Aapke TPA ne phone par kaha tha ki {cover} tak koi dikkat nahin hai.",
              "Your TPA had said on the phone that there would be no problem up to {cover}."),
            V("मेरे पास सारे बिल और डिस्चार्ज समरी है, {phone} पर भेज {g_sakta}।",
              "Mere paas saare bill aur discharge summary hai, {phone} par bhej {g_sakta}.",
              "I have all the bills and the discharge summary; I can send them from {phone}."),
        ),
        L(
            V("अगर {days} दिन में बाक़ी {bill} का सेटलमेंट नहीं हुआ, तो मैं लोकपाल के पास {g_jaunga}।",
              "Agar {days} din mein baaki {bill} ka settlement nahin hua, to main lokpal ke paas {g_jaunga}.",
              "If the rest of the {bill} is not settled within {days} days, I will go to the insurance ombudsman."),
            V("{days} दिन में जवाब दीजिए, वरना मुझे आगे शिकायत करनी पड़ेगी।",
              "{days} din mein jawaab dijiye, warna mujhe aage shikaayat karni padegi.",
              "Please reply within {days} days, otherwise I will have to take the complaint further."),
        ),
        OPT(
            V("प्लीज़ {phone} पर मुझे लिखित कारण भेजिए कि क्लेम क्यों कटा।",
              "Please {phone} par mujhe likhit kaaran bhejiye ki claim kyun kata.",
              "Please send me the reason in writing on {phone} for why the claim was cut."),
            V("{claim} पर स्टेटस अपडेट कीजिए और मुझे कॉल कर लीजिए।",
              "{claim} par status update kijiye aur mujhe call kar lijiye.",
              "Please update the status on {claim} and give me a call."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A motor claim after a small accident
# --------------------------------------------------------------------------

def b_motor(rng):
    name, g, _ = S.gendered(rng)
    estimate = rng.randrange(15, 90) * 1000
    approved = int(estimate * rng.choice([0.4, 0.5, 0.6]) // 500) * 500
    d1, d2 = S.two_dates(rng, 2, 12)
    return dict(
        name=name, insurer=S.pick(rng, E.INSURER), city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY), garage=S.pick(rng, E.SHOP),
        estimate=num(estimate), approved=num(approved),
        idv=num(rng.randrange(3, 9) * 100000),
        reg=S.vehicle_reg(rng),
        policy=S.alpha_code(rng, 2, 7, [2, 3, 4]),
        d1=d1, d2=d2, surveyor=S.person(rng, "m"), phone=S.phone(rng),
        days=small(rng.choice([3, 5, 7, 10])), **g)


sc_motor = Scenario(
    "motor_claim", "A motor insurance claim after an accident",
    ["insurance", "vehicle", "amounts", "negation", "condition", "self-correction"],
    b_motor,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {city} से, गाड़ी के क्लेम के बारे में बात करनी थी।",
              "{greet}, main {name} {g_bol} {city} se, gaadi ke claim ke baare mein baat karni thi.",
              "{greet}, this is {name} from {city}; I wanted to talk about a vehicle claim."),
            V("{greet}, {name} {g_bol}, {insurer} में मेरी गाड़ी का बीमा है।",
              "{greet}, {name} {g_bol}, {insurer} mein meri gaadi ka beema hai.",
              "{greet}, this is {name}; my vehicle is insured with {insurer}."),
        ),
        L(
            V("{d1} को {locality} के पास मेरी गाड़ी को पीछे से एक ऑटो ने ठोक दिया।",
              "{d1} ko {locality} ke paas meri gaadi ko peeche se ek auto ne thok diya.",
              "On {d1}, near {locality}, an auto-rickshaw hit my car from behind."),
            V("एक्सीडेंट {d1} को {locality} वाली रोड पर हुआ, नुक़सान पीछे की तरफ़ है।",
              "Accident {d1} ko {locality} waali road par hua, nuksaan peeche ki taraf hai.",
              "The accident happened on {d1} on the road at {locality}; the damage is at the rear."),
        ),
        L(
            V("गाड़ी का नंबर {reg} है और पॉलिसी नंबर {policy}।",
              "Gaadi ka number {reg} hai aur policy number {policy}.",
              "The vehicle number is {reg} and the policy number is {policy}."),
            V("रजिस्ट्रेशन {reg} है, पॉलिसी {policy} पर चल रही है, आईडीवी {idv} है।",
              "Registration {reg} hai, policy {policy} par chal rahi hai, IDV {idv} hai.",
              "The registration is {reg}, the policy running is {policy}, and the IDV is {idv}."),
        ),
        L(
            V("{garage} ने {estimate} का एस्टिमेट दिया, पर आपने {approved} ही पास किया।",
              "{garage} ne {estimate} ka estimate diya, par aapne {approved} hi paas kiya.",
              "{garage} gave an estimate of {estimate}, but you have passed only {approved}."),
            V("एस्टिमेट {approved} का नहीं था, {estimate} का था, बाक़ी मुझे भरना पड़ेगा।",
              "Estimate {approved} ka nahin tha, {estimate} ka tha, baaki mujhe bharna padega.",
              "The estimate was not {approved}, it was {estimate}; I will have to pay the rest."),
        ),
        OPT(
            V("सर्वेयर {surveyor} जी {d2} को आए थे, उन्होंने फ़ोटो भी ले लिए थे।",
              "Surveyor {surveyor} ji {d2} ko aaye the, unhone photo bhi le liye the.",
              "The surveyor, {surveyor}, came on {d2} and took photographs as well."),
            V("{d2} को सर्वे {surveyor} जी ने किया, रिपोर्ट भी उन्हीं ने लगाई।",
              "{d2} ko survey {surveyor} ji ne kiya, report bhi unhi ne lagaayi.",
              "The survey was done by {surveyor} on {d2}, and he filed the report too."),
        ),
        OPT(
            V("मेरी ग़लती नहीं थी, ऑटो वाला ग़लत साइड से आया था, {locality} पर सीसीटीवी भी है।",
              "Meri galati nahin thi, auto waala galat side se aaya tha, {locality} par CCTV bhi hai.",
              "It was not my fault; the auto came from the wrong side, and there is CCTV at {locality} too."),
            V("न मैंने गाड़ी ख़ुद ठीक करवाई, न कोई पार्ट बदला, सब {garage} में जैसा है वैसा खड़ा है।",
              "Na maine gaadi khud theek karvaayi, na koi part badla, sab {garage} mein jaisa hai waisa khada hai.",
              "I have not got the car repaired myself nor changed any part; it is standing at {garage} just as it was."),
        ),
        OPT(
            V("गाड़ी {d2} से {garage} में खड़ी है और हर दिन का किराया लग रहा है।",
              "Gaadi {d2} se {garage} mein khadi hai aur har din ka kiraaya lag raha hai.",
              "The car has been standing at {garage} since {d2}, and a charge is adding up every day."),
            V("मेरा पिछले साल का कोई क्लेम नहीं था, नो क्लेम बोनस भी {policy} में जुड़ा है।",
              "Mera pichhle saal ka koi claim nahin tha, no claim bonus bhi {policy} mein juda hai.",
              "I had no claim last year, and the no-claim bonus is attached to {policy} as well."),
        ),
        OPT(
            V("बंपर और डिक्की दोनों बदलने हैं, इसलिए {estimate} बना है।",
              "Bumper aur dikki dono badalne hain, isliye {estimate} bana hai.",
              "Both the bumper and the boot have to be replaced, which is why it comes to {estimate}."),
            V("{insurer} के ऐप में क्लेम स्टेटस अभी तक पेंडिंग ही दिख रहा है।",
              "{insurer} ke app mein claim status abhi tak pending hi dikh raha hai.",
              "In the {insurer} app the claim status still shows as pending."),
        ),
        L(
            V("अगर {days} दिन में पूरा {estimate} पास नहीं हुआ, तो मैं शिकायत दर्ज {g_karunga}।",
              "Agar {days} din mein poora {estimate} paas nahin hua, to main shikaayat darj {g_karunga}.",
              "If the full {estimate} is not approved within {days} days, I will register a complaint."),
            V("{days} दिन में पेमेंट {garage} को सीधे भेज दीजिए, तभी गाड़ी छूटेगी।",
              "{days} din mein payment {garage} ko seedhe bhej dijiye, tabhi gaadi chootegi.",
              "Please send the payment directly to {garage} within {days} days; only then will the car be released."),
        ),
        L(
            V("मुझे {phone} पर बता दीजिए कि बाक़ी रक़म कब तक आएगी।",
              "Mujhe {phone} par bata dijiye ki baaki raqam kab tak aayegi.",
              "Please tell me on {phone} by when the remaining amount will come."),
            V("{reg} गाड़ी का फ़ाइनल लेटर मुझे मेल पर भेज दीजिए।",
              "{reg} gaadi ka final letter mujhe mail par bhej dijiye.",
              "Please send me the final letter for vehicle {reg} by email."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A policy shown as lapsed although the premium was paid
# --------------------------------------------------------------------------

def b_lapse(rng):
    name, g, _ = S.gendered(rng)
    premium = rng.randrange(3, 40) * 1000
    cover_lakh = rng.choice([5, 10, 15, 20, 25])
    d1, d2 = S.two_dates(rng, 5, 25)
    right = "".join(str(rng.randrange(10)) for _ in range(6))
    second = str((int(right[1]) + rng.choice([1, 5, 8])) % 10)
    return dict(
        name=name, insurer=S.pick(rng, E.INSURER), bank=S.pick(rng, E.BANK),
        premium=num(premium), cover=num(cover_lakh * 100000),
        d1=d1, d2=d2, wpol=digits(right[0] + second), policy=digits(right),
        agent=S.person(rng, "m"), phone=S.phone(rng),
        nominee=S.person(rng, "f"), days=small(rng.choice([3, 5, 7, 10])),
        ref=S.numeric_code(rng, 10, [3, 3, 4]), **g)


sc_lapse = Scenario(
    "policy_lapse", "A policy shown as lapsed although the premium was paid",
    ["insurance", "amounts", "digits", "negation", "condition", "self-correction"],
    b_lapse,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, {insurer} में मेरी पॉलिसी चल रही है।",
              "{greet}, main {name} {g_bol}, {insurer} mein meri policy chal rahi hai.",
              "{greet}, this is {name}; I have a policy running with {insurer}."),
            V("{greet}, {name} {g_bol}, मेरी पॉलिसी लैप्स दिखा दी गई है, जबकि प्रीमियम भरा हुआ है।",
              "{greet}, {name} {g_bol}, meri policy lapse dikha di gayi hai, jabki premium bhara hua hai.",
              "{greet}, this is {name}; my policy has been shown as lapsed even though the premium is paid."),
        ),
        L(
            V("पॉलिसी नंबर {wpol} है, नहीं नहीं, {policy} है।",
              "Policy number {wpol} hai, nahin nahin, {policy} hai.",
              "The policy number is {wpol} — no, no, it is {policy}."),
            V("नंबर {wpol}, सॉरी, {policy} है, और कवर {cover} का है।",
              "Number {wpol}, sorry, {policy} hai, aur cover {cover} ka hai.",
              "The number is {wpol} — sorry, {policy} — and the cover is {cover}."),
        ),
        L(
            V("मैंने {d1} को {premium} का प्रीमियम {bank} से ऑनलाइन भरा था।",
              "Maine {d1} ko {premium} ka premium {bank} se online bhara tha.",
              "On {d1} I paid the premium of {premium} online through {bank}."),
            V("{premium} का प्रीमियम {d1} को कट भी गया था, स्टेटमेंट में दिख रहा है।",
              "{premium} ka premium {d1} ko kat bhi gaya tha, statement mein dikh raha hai.",
              "The premium of {premium} was debited on {d1} as well; it shows in the statement."),
        ),
        L(
            V("फिर भी {d2} को मैसेज आया कि पॉलिसी लैप्स हो गई है।",
              "Phir bhi {d2} ko message aaya ki policy lapse ho gayi hai.",
              "Even so, on {d2} a message came saying the policy had lapsed."),
            V("{d2} को पोर्टल पर स्टेटस लैप्स दिखने लगा, जबकि पैसा {d1} को ही चला गया था।",
              "{d2} ko portal par status lapse dikhne laga, jabki paisa {d1} ko hi chala gaya tha.",
              "On {d2} the portal began showing the status as lapsed, although the money had gone on {d1} itself."),
        ),
        L(
            V("पेमेंट का रेफ़रेंस नंबर {ref} है, बैंक स्टेटमेंट भी मेरे पास है।",
              "Payment ka reference number {ref} hai, bank statement bhi mere paas hai.",
              "The payment reference number is {ref}, and I have the bank statement too."),
            V("ट्रांज़ैक्शन नंबर {ref} है, {bank} वालों ने भी कन्फ़र्म किया है।",
              "Transaction number {ref} hai, {bank} waalon ne bhi confirm kiya hai.",
              "The transaction number is {ref}, and {bank} has confirmed it as well."),
        ),
        OPT(
            V("मैंने {premium} की कोई किश्त नहीं छोड़ी, और न ही पॉलिसी सरेंडर के लिए कहा था।",
              "Maine {premium} ki koi kisht nahin chhodi, aur na hi policy surrender ke liye kaha tha.",
              "I have not missed a single {premium} instalment, nor did I ask for the policy to be surrendered."),
            V("न मुझे कोई रिमाइंडर आया, न {agent} जी ने कुछ बताया {d1} के बाद।",
              "Na mujhe koi reminder aaya, na {agent} ji ne kuch bataaya {d1} ke baad.",
              "I received no reminder, and {agent} told me nothing after {d1} either."),
        ),
        OPT(
            V("एजेंट {agent} जी से बात हुई थी, उन्होंने कहा था ऑफ़िस में अपडेट हो जाएगा।",
              "Agent {agent} ji se baat hui thi, unhone kaha tha office mein update ho jaayega.",
              "I had spoken to the agent, {agent}, and he said it would be updated at the office."),
            V("नॉमिनी में {nominee} का नाम है, वो भी एक बार चेक कर लीजिए।",
              "Nominee mein {nominee} ka naam hai, wo bhi ek baar check kar lijiye.",
              "The nominee is {nominee}; please check that once as well."),
        ),
        OPT(
            V("अगर पॉलिसी लैप्स रही तो {cover} का कवर ख़त्म हो जाएगा, ये मुझे मंज़ूर नहीं।",
              "Agar policy lapse rahi to {cover} ka cover khatam ho jaayega, ye mujhe manzoor nahin.",
              "If the policy stays lapsed, the cover of {cover} will end, and that is not acceptable to me."),
            V("मुझे दोबारा {premium} भरने के लिए मत कहिएगा, एक बार पैसा जा चुका है।",
              "Mujhe dobaara {premium} bharne ke liye mat kahiyega, ek baar paisa ja chuka hai.",
              "Please do not ask me to pay {premium} again; the money has already gone once."),
        ),
        L(
            V("अगर {days} दिन में पॉलिसी एक्टिव नहीं हुई, तो मैं लिखित शिकायत {g_karunga}।",
              "Agar {days} din mein policy active nahin hui, to main likhit shikaayat {g_karunga}.",
              "If the policy is not made active within {days} days, I will file a written complaint."),
            V("{days} दिन में स्टेटस ठीक कीजिए और {phone} पर कन्फ़र्मेशन भेजिए।",
              "{days} din mein status theek kijiye aur {phone} par confirmation bhejiye.",
              "Please correct the status within {days} days and send the confirmation to {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A two-wheeler theft claim
# --------------------------------------------------------------------------

def b_theft(rng):
    name, g, _ = S.gendered(rng)
    idv = rng.randrange(35, 120) * 1000
    offered = int(idv * rng.choice([0.5, 0.6, 0.7]) // 500) * 500
    d1, d2 = S.two_dates(rng, 1, 8)
    return dict(
        name=name, insurer=S.pick(rng, E.INSURER), city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY), idv=num(idv), offered=num(offered),
        reg=S.vehicle_reg(rng),
        policy=S.alpha_code(rng, 2, 6, [2, 3, 3]),
        fir=S.numeric_code(rng, 6, [3, 3]), d1=d1, d2=d2,
        phone=S.phone(rng), days=small(rng.choice([7, 10, 15])),
        shop=S.pick(rng, E.SHOP), **g)


sc_theft = Scenario(
    "vehicle_theft", "A two-wheeler theft claim",
    ["insurance", "vehicle", "amounts", "negation", "condition", "self-correction"],
    b_theft,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {city} से, मेरी गाड़ी चोरी हो गई है।",
              "{greet}, main {name} {g_bol} {city} se, meri gaadi chori ho gayi hai.",
              "{greet}, this is {name} from {city}; my vehicle has been stolen."),
            V("{greet}, {name} {g_bol}, {insurer} में मेरी स्कूटी का बीमा है, वो चोरी हो गई।",
              "{greet}, {name} {g_bol}, {insurer} mein meri scooty ka beema hai, wo chori ho gayi.",
              "{greet}, this is {name}; my scooter is insured with {insurer}, and it has been stolen."),
        ),
        L(
            V("{d1} को रात में {locality} के बाहर से गाड़ी ग़ायब हो गई।",
              "{d1} ko raat mein {locality} ke baahar se gaadi gaayab ho gayi.",
              "On the night of {d1} the vehicle disappeared from outside {locality}."),
            V("गाड़ी {shop} के सामने खड़ी थी, और {d1} की सुबह वहाँ नहीं मिली।",
              "Gaadi {shop} ke saamne khadi thi, aur {d1} ki subah wahaan nahin mili.",
              "The vehicle was parked in front of {shop}, and on the morning of {d1} it was not there."),
        ),
        L(
            V("एफ़आईआर {d2} को दर्ज करवा दी थी, नंबर {fir} है।",
              "FIR {d2} ko darj karva di thi, number {fir} hai.",
              "I had the FIR registered on {d2}; the number is {fir}."),
            V("थाने में {d2} को रिपोर्ट लिखवाई, एफ़आईआर नंबर {fir} मिला।",
              "Thaane mein {d2} ko report likhvaayi, FIR number {fir} mila.",
              "I filed the report at the police station on {d2} and got FIR number {fir}."),
        ),
        L(
            V("गाड़ी का नंबर {reg} है और पॉलिसी {policy} पर है।",
              "Gaadi ka number {reg} hai aur policy {policy} par hai.",
              "The vehicle number is {reg} and the policy is {policy}."),
            V("रजिस्ट्रेशन {reg}, पॉलिसी {policy}, दोनों काग़ज़ मेरे पास हैं।",
              "Registration {reg}, policy {policy}, dono kaagaz mere paas hain.",
              "Registration {reg}, policy {policy} — I have both papers with me."),
        ),
        L(
            V("पॉलिसी में आईडीवी {idv} लिखी है, पर आप {offered} दे रहे हैं।",
              "Policy mein IDV {idv} likhi hai, par aap {offered} de rahe hain.",
              "The policy states an IDV of {idv}, but you are offering {offered}."),
            V("आपने {offered} ऑफ़र किया है, सॉरी, {offered} ही कहा है, जबकि आईडीवी {idv} है।",
              "Aapne {offered} offer kiya hai, sorry, {offered} hi kaha hai, jabki IDV {idv} hai.",
              "You have offered {offered} — sorry, you did say {offered} — whereas the IDV is {idv}."),
        ),
        OPT(
            V("चाबी मेरे पास ही थी, और गाड़ी लॉक करके ही {shop} के सामने खड़ी की थी।",
              "Chaabi mere paas hi thi, aur gaadi lock karke hi {shop} ke saamne khadi ki thi.",
              "The key was with me, and I had parked the vehicle locked in front of {shop}."),
            V("न गाड़ी किसी को उधार दी थी, न कोई किश्त बाक़ी थी {d1} तक।",
              "Na gaadi kisi ko udhaar di thi, na koi kisht baaki thi {d1} tak.",
              "I had not lent the vehicle to anyone, and no instalment was pending as of {d1}."),
        ),
        OPT(
            V("पुलिस ने {d2} के बाद अभी तक कुछ नहीं बताया, फ़ाइनल रिपोर्ट का इंतज़ार है।",
              "Police ne {d2} ke baad abhi tak kuch nahin bataaya, final report ka intezaar hai.",
              "The police have told me nothing since {d2}; I am waiting for the final report."),
            V("दोनों चाबियाँ मैंने आपके ऑफ़िस में {d2} को जमा कर दी थीं।",
              "Dono chaabiyaan maine aapke office mein {d2} ko jama kar di theen.",
              "I deposited both keys at your office on {d2}."),
        ),
        OPT(
            V("रोज़ का आना-जाना मुश्किल हो गया है, {city} में ऑटो का ख़र्चा अलग है।",
              "Roz ka aana-jaana mushkil ho gaya hai, {city} mein auto ka kharcha alag hai.",
              "Getting around every day has become difficult, and the auto fare in {city} is a separate expense."),
            V("{policy} में थेफ़्ट कवर साफ़ लिखा है, मैंने ख़ुद पढ़ा है।",
              "{policy} mein theft cover saaf likha hai, maine khud padha hai.",
              "Theft cover is clearly written in {policy}; I have read it myself."),
        ),
        L(
            V("अगर {days} दिन में पूरी {idv} नहीं मिली, तो मैं लोकपाल के पास {g_jaunga}।",
              "Agar {days} din mein poori {idv} nahin mili, to main lokpal ke paas {g_jaunga}.",
              "If I do not get the full {idv} within {days} days, I will go to the ombudsman."),
            V("{days} दिन में फ़ाइनल ऑफ़र लिखित में भेजिए, {phone} पर कॉल भी कर लीजिए।",
              "{days} din mein final offer likhit mein bhejiye, {phone} par call bhi kar lijiye.",
              "Please send the final offer in writing within {days} days, and call me on {phone} as well."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A renewal notice with the wrong details on it
# --------------------------------------------------------------------------

def b_renewal(rng):
    name, g, _ = S.gendered(rng)
    old_p = rng.randrange(4, 25) * 1000
    new_p = old_p + rng.randrange(1, 12) * 1000
    cover_lakh = rng.choice([3, 5, 10, 15])
    d1, d2 = S.two_dates(rng, 5, 20)
    return dict(
        name=name, insurer=S.pick(rng, E.INSURER), city=S.pick(rng, E.CITY),
        old_p=num(old_p), new_p=num(new_p), cover=num(cover_lakh * 100000),
        bigger=num(cover_lakh * 100000 + rng.choice([200000, 500000])),
        d1=d1, d2=d2, policy=S.alpha_code(rng, 3, 5, [3, 2, 3]),
        nominee=S.person(rng), agent=S.person(rng), phone=S.phone(rng),
        age=small(rng.randrange(30, 60)),
        days=small(rng.choice([3, 5, 7])), **g)


sc_renewal = Scenario(
    "renewal_mismatch", "A renewal notice with the wrong details",
    ["insurance", "amounts", "dates", "negation", "condition", "self-correction"],
    b_renewal,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, {insurer} से रिन्यूअल नोटिस आया है।",
              "{greet}, main {name} {g_bol}, {insurer} se renewal notice aaya hai.",
              "{greet}, this is {name}; a renewal notice has come from {insurer}."),
            V("{greet}, {name} {g_bol} {city} से, रिन्यूअल लेटर में कई चीज़ें ग़लत हैं।",
              "{greet}, {name} {g_bol} {city} se, renewal letter mein kai cheezein galat hain.",
              "{greet}, this is {name} from {city}; several things are wrong in the renewal letter."),
        ),
        L(
            V("पॉलिसी नंबर {policy} है, और रिन्यूअल की तारीख़ {d1} लिखी है।",
              "Policy number {policy} hai, aur renewal ki taareekh {d1} likhi hai.",
              "The policy number is {policy}, and the renewal date is given as {d1}."),
            V("{policy} वाली पॉलिसी {d1} को रिन्यू होनी है, ऐसा नोटिस में लिखा है।",
              "{policy} waali policy {d1} ko renew honi hai, aisa notice mein likha hai.",
              "The notice says policy {policy} is due for renewal on {d1}."),
        ),
        L(
            V("पिछली बार प्रीमियम {old_p} था, और अब {new_p} माँगा जा रहा है।",
              "Pichhli baar premium {old_p} tha, aur ab {new_p} maanga ja raha hai.",
              "Last time the premium was {old_p}, and now {new_p} is being asked for."),
            V("प्रीमियम {old_p} से सीधे {new_p} कर दिया, और कारण कुछ नहीं लिखा।",
              "Premium {old_p} se seedhe {new_p} kar diya, aur kaaran kuch nahin likha.",
              "The premium has gone straight from {old_p} to {new_p}, with no reason given."),
        ),
        L(
            V("{policy} में कवर {bigger} दिखा रहे हैं, जबकि मेरा कवर {cover} का ही था।",
              "{policy} mein cover {bigger} dikha rahe hain, jabki mera cover {cover} ka hi tha.",
              "On {policy} the cover is being shown as {bigger}, whereas my cover was only {cover}."),
            V("मुझे {bigger} का प्लान नहीं चाहिए, नहीं, {policy} वाला {cover} ही ठीक है।",
              "Mujhe {bigger} ka plan nahin chaahiye, nahin, {policy} waala {cover} hi theek hai.",
              "I do not want the {bigger} plan — no, the {cover} on {policy} is fine for me."),
        ),
        L(
            V("नॉमिनी में {nominee} का नाम है, वो सही है, पर उम्र {age} ग़लत छपी है।",
              "Nominee mein {nominee} ka naam hai, wo sahi hai, par umar {age} galat chhapi hai.",
              "The nominee is {nominee}, which is right, but the age has been printed wrongly as {age}."),
            V("{nominee} का नाम तो ठीक है, पर पता पुराना छपा है नोटिस में।",
              "{nominee} ka naam to theek hai, par pata purana chhapa hai notice mein.",
              "The name {nominee} is correct, but the address printed on the notice is the old one."),
        ),
        OPT(
            V("मैंने कोई ऐड-ऑन नहीं लिया था, फिर {new_p} कैसे बन गया?",
              "Maine koi add-on nahin liya tha, phir {new_p} kaise ban gaya?",
              "I had not taken any add-on, so how did it come to {new_p}?"),
            V("न मैंने प्लान बदलने को कहा, न {agent} जी ने मुझसे पूछा।",
              "Na maine plan badalne ko kaha, na {agent} ji ne mujhse poocha.",
              "I did not ask for the plan to be changed, nor did {agent} ask me about it."),
        ),
        OPT(
            V("{agent} जी ने {d2} को कहा था कि प्रीमियम {old_p} ही रहेगा।",
              "{agent} ji ne {d2} ko kaha tha ki premium {old_p} hi rahega.",
              "{agent} had said on {d2} that the premium would stay at {old_p}."),
            V("पिछले साल का कोई क्लेम नहीं लिया, फिर भी {new_p} माँग रहे हैं।",
              "Pichhle saal ka koi claim nahin liya, phir bhi {new_p} maang rahe hain.",
              "I took no claim last year, and still {new_p} is being asked for."),
        ),
        OPT(
            V("अगर प्रीमियम {old_p} के आसपास रहे, तो मैं {d1} से पहले भर {g_dunga}।",
              "Agar premium {old_p} ke aaspaas rahe, to main {d1} se pehle bhar {g_dunga}.",
              "If the premium stays around {old_p}, I will pay it before {d1}."),
            V("सुधरा हुआ नोटिस {phone} पर व्हाट्सएप कर दीजिए, मैं देख {g_lunga}।",
              "Sudhra hua notice {phone} par WhatsApp kar dijiye, main dekh {g_lunga}.",
              "Please send the corrected notice on WhatsApp to {phone} and I will look at it."),
        ),
        L(
            V("अगर {days} दिन में {policy} ठीक नहीं हुआ, तो मैं ये पॉलिसी रिन्यू नहीं {g_karunga}।",
              "Agar {days} din mein {policy} theek nahin hua, to main ye policy renew nahin {g_karunga}.",
              "If {policy} is not corrected within {days} days, I will not renew it."),
            V("{days} दिन में ठीक करके {phone} पर भेजिए, वरना मैं दूसरी कंपनी देख {g_lunga}।",
              "{days} din mein theek karke {phone} par bhejiye, warna main doosri company dekh {g_lunga}.",
              "Please correct it and send it to {phone} within {days} days, otherwise I will look at another company."),
        ),
    ],
)


SCENARIOS = [sc_crop, sc_health_claim, sc_motor, sc_lapse, sc_theft, sc_renewal]


# Openers that do not begin with a greeting.
sc_crop.lines[0].variants += [
    V("{village} से {name} {g_bol}, फ़सल बीमा का पैसा अब तक नहीं मिला।",
      "{village} se {name} {g_bol}, fasal beema ka paisa ab tak nahin mila.",
      "This is {name} from {village}; the crop insurance money has still not come."),
    V("मेरी {crop} की फ़सल {d1} की बारिश में ख़राब हो गई थी, और क्लेम अटका है।",
      "Meri {crop} ki fasal {d1} ki baarish mein kharaab ho gayi thi, aur claim atka hai.",
      "My {crop} was ruined in the rain on {d1}, and the claim is stuck."),
]

sc_health_claim.lines[0].variants += [
    V("{hospital} में मेरे {relation} भर्ती थे, और कैशलेस क्लेम मना कर दिया गया।",
      "{hospital} mein mere {relation} bharti the, aur cashless claim mana kar diya gaya.",
      "My {relation} was admitted at {hospital}, and the cashless claim was refused."),
    V("पॉलिसी {policy} पर एक क्लेम अटका हुआ है, उसी के बारे में बात करनी थी।",
      "Policy {policy} par ek claim atka hua hai, usi ke baare mein baat karni thi.",
      "A claim on policy {policy} is stuck, and that is what I wanted to talk about."),
]

sc_motor.lines[0].variants += [
    V("{d1} को मेरी गाड़ी का एक्सीडेंट हुआ था, और क्लेम में पैसा कम पास हुआ है।",
      "{d1} ko meri gaadi ka accident hua tha, aur claim mein paisa kam paas hua hai.",
      "My car had an accident on {d1}, and too little has been approved on the claim."),
    V("गाड़ी नंबर {reg} का क्लेम चल रहा है, उसी को लेकर बात करनी थी।",
      "Gaadi number {reg} ka claim chal raha hai, usi ko lekar baat karni thi.",
      "A claim is running on vehicle number {reg}, and that is what I wanted to discuss."),
]

sc_lapse.lines[0].variants += [
    V("मेरी पॉलिसी लैप्स बता दी गई है, जबकि {d1} को प्रीमियम भर {g_chuka} हूँ।",
      "Meri policy lapse bata di gayi hai, jabki {d1} ko premium bhar {g_chuka} hoon.",
      "My policy has been declared lapsed, although I paid the premium on {d1}."),
    V("{name} {g_bol}, पॉलिसी {policy} का स्टेटस ग़लत दिख रहा है।",
      "{name} {g_bol}, policy {policy} ka status galat dikh raha hai.",
      "This is {name}; the status of policy {policy} is showing wrongly."),
]

sc_theft.lines[0].variants += [
    V("{d1} की रात मेरी गाड़ी चोरी हो गई, और क्लेम का पैसा कम बताया जा रहा है।",
      "{d1} ki raat meri gaadi chori ho gayi, aur claim ka paisa kam bataaya ja raha hai.",
      "My vehicle was stolen on the night of {d1}, and the claim amount being offered is too little."),
    V("गाड़ी नंबर {reg} की चोरी का क्लेम लगाया था, उसी के बारे में पूछना था।",
      "Gaadi number {reg} ki chori ka claim lagaaya tha, usi ke baare mein poochna tha.",
      "I filed a theft claim for vehicle number {reg}, and I wanted to ask about it."),
]

sc_renewal.lines[0].variants += [
    V("{insurer} से रिन्यूअल नोटिस आया है, और उसमें कई चीज़ें ग़लत छपी हैं।",
      "{insurer} se renewal notice aaya hai, aur usmein kai cheezein galat chhapi hain.",
      "A renewal notice has come from {insurer}, and several things on it are printed wrongly."),
    V("पॉलिसी {policy} का प्रीमियम अचानक {new_p} कर दिया गया है।",
      "Policy {policy} ka premium achaanak {new_p} kar diya gaya hai.",
      "The premium on policy {policy} has suddenly been raised to {new_p}."),
]
