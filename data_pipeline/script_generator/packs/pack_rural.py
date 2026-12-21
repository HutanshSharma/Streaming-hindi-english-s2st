# Farming, the mandi, land records and village services.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, digits, num, percent, small, weekday


# --------------------------------------------------------------------------
# A mandi sale whose payment has not come
# --------------------------------------------------------------------------

def b_mandi(rng):
    name, g, _ = S.gendered(rng)
    quintal = rng.randrange(20, 120)
    rate = rng.randrange(18, 70) * 100
    paid = int(quintal * rate * rng.choice([0.4, 0.5, 0.6]) // 1000) * 1000
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, village=S.pick(rng, E.VILLAGE), city=S.pick(rng, E.CITY),
        crop=S.pick(rng, E.CROP), quintal=num(quintal), rate=num(rate),
        total=num(quintal * rate), paid=num(paid),
        left=num(quintal * rate - paid), d1=d1, d2=d2,
        trader=S.person(rng, "m"), bank=S.pick(rng, E.BANK),
        slip=S.numeric_code(rng, 7, [3, 4]), phone=S.phone(rng),
        days=small(rng.choice([5, 7, 10, 15])), **g)


sc_mandi = Scenario(
    "mandi_payment", "A mandi sale whose payment is still short",
    ["rural", "amounts", "numbers", "negation", "condition", "self-correction"],
    b_mandi,
    [
        L(
            V("{greet}, मैं {village} से {name} {g_bol}, मंडी के पैसे की बात है।",
              "{greet}, main {village} se {name} {g_bol}, mandi ke paise ki baat hai.",
              "{greet}, this is {name} from {village}; this is about the mandi payment."),
            V("{greet}, {name} {g_bol}, {city} मंडी में फ़सल बेची थी।",
              "{greet}, {name} {g_bol}, {city} mandi mein fasal bechi thi.",
              "{greet}, this is {name}; I sold my crop at the {city} mandi."),
        ),
        L(
            V("मैंने {d1} को {quintal} क्विंटल {crop} बेची थी।",
              "Maine {d1} ko {quintal} quintal {crop} bechi thi.",
              "On {d1} I sold {quintal} quintals of {crop}."),
            V("{crop} {quintal} क्विंटल थी, सॉरी, {quintal} ही तुली थी काँटे पर।",
              "{crop} {quintal} quintal thi, sorry, {quintal} hi tuli thi kaante par.",
              "The {crop} was {quintal} quintals — sorry, {quintal} is what was weighed on the scale."),
        ),
        L(
            V("भाव {rate} रुपये क्विंटल तय हुआ था, यानी कुल {total}।",
              "Bhaav {rate} rupaye quintal tay hua tha, yaani kul {total}.",
              "The rate agreed was {rate} rupees a quintal, making {total} in all."),
            V("{rate} के हिसाब से {total} बनता है, पर मिले सिर्फ़ {paid}।",
              "{rate} ke hisaab se {total} banta hai, par mile sirf {paid}.",
              "At {rate} it works out to {total}, but only {paid} has come."),
        ),
        L(
            V("तौल पर्ची नंबर {slip} है, आढ़ती {trader} जी के यहाँ से।",
              "Taul parchi number {slip} hai, aadhti {trader} ji ke yahaan se.",
              "The weighing slip number is {slip}, from the commission agent {trader}."),
            V("{trader} जी ने {slip} वाली पर्ची दी थी, वो मेरे पास है।",
              "{trader} ji ne {slip} waali parchi di thi, wo mere paas hai.",
              "{trader} gave me the slip numbered {slip}, and I have it with me."),
        ),
        L(
            V("बाक़ी {left} अब तक नहीं आए, और {d2} को भी टाल दिया गया।",
              "Baaki {left} ab tak nahin aaye, aur {d2} ko bhi taal diya gaya.",
              "The remaining {left} has still not come, and I was put off on {d2} as well."),
            V("न {left} मिले, न कोई तारीख़ दी गई {d2} के बाद।",
              "Na {left} mile, na koi taareekh di gayi {d2} ke baad.",
              "I neither got the {left} nor was I given any date after {d2}."),
        ),
        OPT(
            V("पैसा {bank} वाले खाते में आना है, जो {name} के नाम पर है।",
              "Paisa {bank} waale khaate mein aana hai, jo {name} ke naam par hai.",
              "The money has to come into the {bank} account, which is in the name of {name}."),
            V("न मैंने फ़सल कहीं और बेची, न कोई उधार बाक़ी है {trader} जी का।",
              "Na maine fasal kahin aur bechi, na koi udhaar baaki hai {trader} ji ka.",
              "I did not sell the crop anywhere else, and nothing is owed to {trader} either."),
        ),
        OPT(
            V("अगली बुवाई सिर पर है, खाद और बीज के लिए {left} चाहिए।",
              "Agli buvaai sir par hai, khaad aur beej ke liye {left} chaahiye.",
              "The next sowing is upon me; I need the {left} for fertiliser and seed."),
            V("मज़दूरी भी देनी है, और {d1} से सब रुका हुआ है।",
              "Mazdoori bhi deni hai, aur {d1} se sab ruka hua hai.",
              "Wages have to be paid too, and everything has been held up since {d1}."),
        ),
        OPT(
            V("मंडी समिति के पास भी {d2} को अर्ज़ी दे {g_chuka} हूँ।",
              "Mandi samiti ke paas bhi {d2} ko arzi de {g_chuka} hoon.",
              "I have also given an application to the mandi committee on {d2}."),
            V("{quintal} क्विंटल का हिसाब तो साफ़ है, फिर देरी क्यों?",
              "{quintal} quintal ka hisaab to saaf hai, phir deri kyun?",
              "The account for {quintal} quintals is perfectly clear, so why the delay?"),
        ),
        L(
            V("अगर {days} दिन में {left} नहीं आए, तो मैं सचिव के पास शिकायत {g_karunga}।",
              "Agar {days} din mein {left} nahin aaye, to main sachiv ke paas shikaayat {g_karunga}.",
              "If the {left} does not come within {days} days, I will complain to the secretary."),
            V("{days} दिन में पैसा भेजिए और {phone} पर बता दीजिए।",
              "{days} din mein paisa bhejiye aur {phone} par bata dijiye.",
              "Please send the money within {days} days and tell me on {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A tractor loan instalment and a wrong penalty
# --------------------------------------------------------------------------

def b_tractor(rng):
    name, g, _ = S.gendered(rng)
    emi = rng.randrange(12, 40) * 1000
    penalty = rng.randrange(5, 30) * 100
    loan_lakh = rng.randrange(4, 12)
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, village=S.pick(rng, E.VILLAGE), bank=S.pick(rng, E.BANK),
        emi=num(emi), penalty=num(penalty), loan=num(loan_lakh * 100000),
        rate=percent(rng.randrange(14, 22)), d1=d1, d2=d2,
        acc=S.numeric_code(rng, 10, [4, 3, 3]), phone=S.phone(rng),
        months=small(rng.choice([24, 36, 48, 60])),
        days=small(rng.choice([5, 7, 10])),
        dealer=S.pick(rng, E.COMPANY), **g)


sc_tractor = Scenario(
    "tractor_loan", "A tractor loan instalment and a wrong penalty",
    ["rural", "amounts", "digits", "negation", "condition", "self-correction"],
    b_tractor,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {village} से, ट्रैक्टर लोन की किश्त के बारे में।",
              "{greet}, main {name} {g_bol} {village} se, tractor loan ki kisht ke baare mein.",
              "{greet}, this is {name} from {village}, calling about a tractor loan instalment."),
            V("{greet}, {name} {g_bol}, {bank} में मेरा ट्रैक्टर लोन चल रहा है।",
              "{greet}, {name} {g_bol}, {bank} mein mera tractor loan chal raha hai.",
              "{greet}, this is {name}; I have a tractor loan running with {bank}."),
        ),
        L(
            V("लोन {loan} का है, {months} महीने के लिए, खाता नंबर {acc}।",
              "Loan {loan} ka hai, {months} mahine ke liye, khaata number {acc}.",
              "The loan is for {loan}, over {months} months, account number {acc}."),
            V("खाता {acc} है, नहीं नहीं, यही लोन खाता है, और रेट {rate} है।",
              "Khaata {acc} hai, nahin nahin, yahi loan khaata hai, aur rate {rate} hai.",
              "The account is {acc} — no, no, that is the loan account, and the rate is {rate}."),
        ),
        L(
            V("किश्त {emi} की है, और मैंने {d1} को जमा कर दी थी।",
              "Kisht {emi} ki hai, aur maine {d1} ko jama kar di thi.",
              "The instalment is {emi}, and I deposited it on {d1}."),
            V("{emi} की किश्त {d1} को ही भरी थी, रसीद भी ली थी।",
              "{emi} ki kisht {d1} ko hi bhari thi, raseed bhi li thi.",
              "I paid the instalment of {emi} on {d1} itself and took a receipt as well."),
        ),
        L(
            V("फिर भी {d2} को {penalty} की पेनल्टी लग गई।",
              "Phir bhi {d2} ko {penalty} ki penalty lag gayi.",
              "Even so, a penalty of {penalty} was levied on {d2}."),
            V("{penalty} का जुर्माना किस बात का है, ये कोई नहीं बता रहा।",
              "{penalty} ka jurmaana kis baat ka hai, ye koi nahin bata raha.",
              "Nobody is telling me what this penalty of {penalty} is for."),
        ),
        L(
            V("मैंने {acc} पर कोई किश्त नहीं छोड़ी, {months} महीने में एक बार भी देर नहीं हुई।",
              "Maine {acc} par koi kisht nahin chhodi, {months} mahine mein ek baar bhi der nahin hui.",
              "I have not missed an instalment on {acc}; in {months} months I was not late even once."),
            V("न मैंने ट्रैक्टर बेचा, न {dealer} से {loan} का कोई और लोन लिया।",
              "Na maine tractor becha, na {dealer} se {loan} ka koi aur loan liya.",
              "I have not sold the tractor, nor taken another loan of {loan} from {dealer}."),
        ),
        OPT(
            V("ब्याज दर {rate} तय हुई थी, पर स्टेटमेंट में ज़्यादा लग रही है।",
              "Byaaj dar {rate} tay hui thi, par statement mein zyaada lag rahi hai.",
              "The interest rate agreed was {rate}, but the statement shows more."),
            V("मुझे {d1} से अब तक का पूरा स्टेटमेंट चाहिए।",
              "Mujhe {d1} se ab tak ka poora statement chaahiye.",
              "I want a full statement from {d1} to date."),
        ),
        OPT(
            V("फ़सल के पैसे आते ही मैं {emi} की किश्त भर {g_dunga}, यही तरीक़ा रहा है।",
              "Fasal ke paise aate hi main {emi} ki kisht bhar {g_dunga}, yahi tareeka raha hai.",
              "As soon as the crop money comes I pay the {emi} instalment; that has always been the way."),
            V("{village} में आपकी शाखा का आदमी भी यही कहता है कि रिकॉर्ड साफ़ है।",
              "{village} mein aapki shaakha ka aadmi bhi yahi kehta hai ki record saaf hai.",
              "Your branch man in {village} also says the record is clear."),
        ),
        OPT(
            V("मैसेज {phone} पर आता है, पर उसमें कारण नहीं लिखा होता।",
              "Message {phone} par aata hai, par usmein kaaran nahin likha hota.",
              "The message comes to {phone}, but it does not give any reason."),
            V("अगर {penalty} बनता भी है तो लिखित में बताइए, तब मैं भर {g_dunga}।",
              "Agar {penalty} banta bhi hai to likhit mein bataaiye, tab main bhar {g_dunga}.",
              "If the {penalty} really is due, tell me in writing and then I will pay it."),
        ),
        L(
            V("अगर {days} दिन में {penalty} वापस नहीं हुआ, तो मैं मैनेजर से {g_milunga}।",
              "Agar {days} din mein {penalty} waapas nahin hua, to main manager se {g_milunga}.",
              "If the {penalty} is not reversed within {days} days, I will go and meet the manager."),
            V("{days} दिन में हिसाब ठीक कीजिए और {phone} पर बता दीजिए।",
              "{days} din mein hisaab theek kijiye aur {phone} par bata dijiye.",
              "Please correct the account within {days} days and tell me on {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A fertiliser order short-delivered
# --------------------------------------------------------------------------

def b_fertiliser(rng):
    name, g, _ = S.gendered(rng)
    bags = rng.randrange(10, 60)
    got = bags - rng.randrange(2, min(9, bags - 1))
    rate = rng.choice([266, 300, 350, 1350, 1700])
    d1 = S.a_date(rng)
    return dict(
        name=name, village=S.pick(rng, E.VILLAGE), shop=S.pick(rng, E.SHOP),
        city=S.pick(rng, E.CITY), crop=S.pick(rng, E.CROP),
        bags=small(bags), got=small(got), short=small(bags - got),
        rate=num(rate), total=num(bags * rate), d1=d1, d2=S.a_date(rng),
        acres=small(rng.randrange(3, 15)), phone=S.phone(rng),
        slip=S.numeric_code(rng, 6, [3, 3]),
        days=small(rng.choice([2, 3, 5])),
        dealer=S.person(rng, "m"), **g)


sc_fertiliser = Scenario(
    "fertiliser_order", "A fertiliser order delivered short",
    ["rural", "numbers", "amounts", "negation", "condition", "self-correction"],
    b_fertiliser,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {village} से, खाद का हिसाब ग़लत है।",
              "{greet}, main {name} {g_bol} {village} se, khaad ka hisaab galat hai.",
              "{greet}, this is {name} from {village}; the fertiliser account is wrong."),
            V("{greet}, {name} {g_bol}, {shop} से खाद ली थी, बोरे कम निकले।",
              "{greet}, {name} {g_bol}, {shop} se khaad li thi, bore kam nikle.",
              "{greet}, this is {name}; I took fertiliser from {shop} and the bags came up short."),
        ),
        L(
            V("मैंने {d1} को {bags} बोरे का पैसा दिया था।",
              "Maine {d1} ko {bags} bore ka paisa diya tha.",
              "On {d1} I paid for {bags} bags."),
            V("{bags} बोरे का ऑर्डर था, सॉरी, {bags} ही लिखवाए थे पर्ची {slip} पर।",
              "{bags} bore ka order tha, sorry, {bags} hi likhvaaye the parchi {slip} par.",
              "The order was for {bags} bags — sorry, {bags} is what was written on slip {slip}."),
        ),
        L(
            V("गाड़ी में सिर्फ़ {got} बोरे आए, यानी {short} कम हैं।",
              "Gaadi mein sirf {got} bore aaye, yaani {short} kam hain.",
              "Only {got} bags came in the vehicle, which means {short} are missing."),
            V("{short} बोरे कम मिले, और बिल पूरे {bags} का बना हुआ है।",
              "{short} bore kam mile, aur bill poore {bags} ka bana hua hai.",
              "I got {short} bags fewer, and the bill has been made for the full {bags}."),
        ),
        L(
            V("रेट {rate} प्रति बोरा था, तो कुल {total} बनता है।",
              "Rate {rate} prati bora tha, to kul {total} banta hai.",
              "The rate was {rate} a bag, so the total comes to {total}."),
            V("{total} मैंने नक़द दिए थे, {dealer} जी ने ख़ुद गिने थे।",
              "{total} maine naqad diye the, {dealer} ji ne khud gine the.",
              "I paid {total} in cash, and {dealer} counted it himself."),
        ),
        L(
            V("खाद {acres} एकड़ {crop} के लिए चाहिए थी, अब कम पड़ जाएगी।",
              "Khaad {acres} ekad {crop} ke liye chaahiye thi, ab kam pad jaayegi.",
              "The fertiliser was needed for {acres} acres of {crop}, and now it will fall short."),
            V("न मैंने बोरे गिनने से मना किया, न {got} में से कोई बोरा वहीं छोड़ा।",
              "Na maine bore ginne se mana kiya, na {got} mein se koi bora wahin chhoda.",
              "I did not refuse to count the bags, nor did I leave any of the {got} behind."),
        ),
        OPT(
            V("पर्ची नंबर {slip} मेरे पास है, उसमें {bags} साफ़ लिखा है।",
              "Parchi number {slip} mere paas hai, usmein {bags} saaf likha hai.",
              "I have slip number {slip}, and {bags} is written on it clearly."),
            V("{d2} को दुकान पर गया था, वहाँ भी कोई सीधा जवाब नहीं मिला।",
              "{d2} ko dukaan par gaya tha, wahaan bhi koi seedha jawaab nahin mila.",
              "I went to the shop on {d2}, and got no straight answer there either."),
        ),
        OPT(
            V("बुवाई का समय निकला जा रहा है, {short} बोरे जल्दी चाहिए।",
              "Buvaai ka samay nikla ja raha hai, {short} bore jaldi chaahiye.",
              "The sowing season is slipping away; I need the {short} bags quickly."),
            V("या तो {short} बोरे भेजिए, या उनका पैसा वापस कीजिए।",
              "Ya to {short} bore bhejiye, ya unka paisa waapas kijiye.",
              "Either send the {short} bags, or return the money for them."),
        ),
        OPT(
            V("{village} के दो और किसान मेरे साथ थे, वो भी गवाह हैं।",
              "{village} ke do aur kisaan mere saath the, wo bhi gawaah hain.",
              "Two other farmers from {village} were with me, and they are witnesses too."),
            V("{village} तक गाड़ी लाने का भाड़ा भी मैंने ही दिया था।",
              "{village} tak gaadi laane ka bhaada bhi maine hi diya tha.",
              "I also paid the cartage for bringing the vehicle to {village}."),
        ),
        L(
            V("अगर {days} दिन में हिसाब नहीं सुधरा, तो मैं कृषि विभाग में शिकायत {g_karunga}।",
              "Agar {days} din mein hisaab nahin sudhra, to main krishi vibhaag mein shikaayat {g_karunga}.",
              "If the account is not corrected within {days} days, I will complain to the agriculture department."),
            V("{days} दिन में बता दीजिए, {phone} पर कॉल कर लीजिए।",
              "{days} din mein bata dijiye, {phone} par call kar lijiye.",
              "Please let me know within {days} days; call me on {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A borewell motor that keeps failing
# --------------------------------------------------------------------------

def b_borewell(rng):
    name, g, _ = S.gendered(rng)
    cost = rng.randrange(8, 60) * 1000
    _feet = rng.randrange(10, 41) * 10
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, village=S.pick(rng, E.VILLAGE), shop=S.pick(rng, E.SHOP),
        city=S.pick(rng, E.CITY), cost=num(cost),
        feet=num(_feet), wfeet=num(_feet + rng.choice([-50, -30, 30, 50])),
        hp=small(rng.choice([3, 5, 7, 8, 10, 12, 15])), d1=d1, d2=d2,
        months=small(rng.randrange(2, 13)),
        mech=S.person(rng, "m"), phone=S.phone(rng),
        acres=small(rng.randrange(2, 12)), crop=S.pick(rng, E.CROP),
        days=small(rng.choice([2, 3, 5])),
        bill=S.alpha_code(rng, 2, 5, [2, 3, 2]), **g)


sc_borewell = Scenario(
    "borewell_repair", "A borewell motor repaired but failing again",
    ["rural", "amounts", "numbers", "negation", "condition", "self-correction"],
    b_borewell,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {village} से, बोरवेल की मोटर फिर ख़राब हो गई।",
              "{greet}, main {name} {g_bol} {village} se, borewell ki motor phir kharaab ho gayi.",
              "{greet}, this is {name} from {village}; the borewell motor has failed again."),
            V("{greet}, {name} {g_bol}, {shop} से मोटर ठीक करवाई थी।",
              "{greet}, {name} {g_bol}, {shop} se motor theek karvaayi thi.",
              "{greet}, this is {name}; I had the motor repaired at {shop}."),
        ),
        L(
            V("मोटर {hp} एचपी की है और बोरिंग {feet} फ़ीट गहरी है।",
              "Motor {hp} HP ki hai aur boring {feet} feet gehri hai.",
              "The motor is {hp} HP and the bore is {feet} feet deep."),
            V("बोरिंग {wfeet} फ़ीट की है, नहीं, {feet} ही है, और मोटर {hp} एचपी की।",
              "Boring {wfeet} feet ki hai, nahin, {feet} hi hai, aur motor {hp} HP ki.",
              "The bore is {wfeet} feet — no, it is {feet} — and the motor is {hp} HP."),
        ),
        L(
            V("{d1} को आपने {cost} लेकर मोटर ठीक की थी।",
              "{d1} ko aapne {cost} lekar motor theek ki thi.",
              "On {d1} you took {cost} and repaired the motor."),
            V("{cost} का बिल बना था, नंबर {bill}, और {months} महीने की गारंटी दी थी।",
              "{cost} ka bill bana tha, number {bill}, aur {months} mahine ki guarantee di thi.",
              "The bill was {cost}, number {bill}, and a guarantee of {months} months was given."),
        ),
        L(
            V("अब {d2} से पानी आना बंद हो गया है, मोटर गर्म हो जाती है।",
              "Ab {d2} se paani aana band ho gaya hai, motor garam ho jaati hai.",
              "Now, since {d2}, the water has stopped coming and the motor heats up."),
            V("{d2} को ही फिर वही आवाज़ आने लगी, जो पहले आती थी।",
              "{d2} ko hi phir wahi aawaaz aane lagi, jo pehle aati thi.",
              "On {d2} the same noise started again, the one it used to make before."),
        ),
        L(
            V("{acres} एकड़ में {crop} खड़ी है, पानी के बिना सूख जाएगी।",
              "{acres} ekad mein {crop} khadi hai, paani ke bina sookh jaayegi.",
              "There is {crop} standing on {acres} acres; without water it will dry up."),
            V("न बिजली की दिक़्क़त है, न {feet} फ़ीट की केबल में कोई फ़ॉल्ट है।",
              "Na bijli ki dikkat hai, na {feet} feet ki cable mein koi fault hai.",
              "There is no problem with the electricity, and no fault in the {feet} feet of cable."),
        ),
        OPT(
            V("{mech} जी ने कहा था कि अब {months} महीने कोई दिक़्क़त नहीं आएगी।",
              "{mech} ji ne kaha tha ki ab {months} mahine koi dikkat nahin aayegi.",
              "{mech} had said there would be no problem for {months} months."),
            V("गारंटी के अंदर है, इसलिए {cost} दोबारा नहीं {g_dunga}।",
              "Guarantee ke andar hai, isliye {cost} dobaara nahin {g_dunga}.",
              "It is within the guarantee, so I will not pay {cost} again."),
        ),
        OPT(
            V("मैंने {hp} एचपी की मोटर किसी और से नहीं खुलवाई, सील वैसी ही है।",
              "Maine {hp} HP ki motor kisi aur se nahin khulvaayi, seal waisi hi hai.",
              "I did not have the {hp} HP motor opened by anyone else; the seal is just as it was."),
            V("बिल {bill} मेरे पास है, {phone} पर फ़ोटो भेज {g_sakta}।",
              "Bill {bill} mere paas hai, {phone} par photo bhej {g_sakta}.",
              "I have bill {bill} and can send a photograph from {phone}."),
        ),
        OPT(
            V("{village} तक आने में आपको ज़्यादा दूर नहीं पड़ेगा।",
              "{village} tak aane mein aapko zyaada door nahin padega.",
              "Coming to {village} will not be very far for you."),
            V("अगर नया पार्ट डालना है तो बता दीजिए, पर {months} महीने की गारंटी में।",
              "Agar naya part daalna hai to bata dijiye, par {months} mahine ki guarantee mein.",
              "If a new part has to be put in, please say so, but within the {months}-month guarantee."),
        ),
        L(
            V("अगर {days} दिन में कोई नहीं आया, तो मैं दूसरे मिस्त्री से करवा {g_lunga}।",
              "Agar {days} din mein koi nahin aaya, to main doosre mistri se karva {g_lunga}.",
              "If nobody comes within {days} days, I will get it done by another mechanic."),
            V("{days} दिन में {mech} जी को भेज दीजिए, {phone} पर टाइम बता दीजिए।",
              "{days} din mein {mech} ji ko bhej dijiye, {phone} par time bata dijiye.",
              "Please send {mech} within {days} days and tell me the time on {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A dairy payment on the wrong fat reading
# --------------------------------------------------------------------------

def b_dairy(rng):
    name, g, _ = S.gendered(rng)
    litres = rng.randrange(20, 120)
    rate = rng.randrange(28, 55)
    d1, d2 = S.two_dates(rng, 5, 20)
    return dict(
        name=name, village=S.pick(rng, E.VILLAGE), city=S.pick(rng, E.CITY),
        litres=num(litres), rate=num(rate), total=num(litres * rate),
        paid=num(int(litres * rate * 0.7 // 10) * 10),
        fat1=small(rng.choice([4, 5, 6])), fat2=small(rng.choice([3, 4])),
        d1=d1, d2=d2, secretary=S.person(rng, "m"),
        code=S.numeric_code(rng, 5, [2, 3]), phone=S.phone(rng),
        bank=S.pick(rng, E.BANK), days=small(rng.choice([3, 5, 7])),
        cows=small(rng.randrange(2, 16)), **g)


sc_dairy = Scenario(
    "dairy_payment", "A dairy payment made on the wrong fat reading",
    ["rural", "numbers", "amounts", "negation", "condition", "self-correction"],
    b_dairy,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {village} से, दूध के पैसे की बात है।",
              "{greet}, main {name} {g_bol} {village} se, doodh ke paise ki baat hai.",
              "{greet}, this is {name} from {village}; this is about the milk payment."),
            V("{greet} {secretary} जी, {name} {g_bol}, मेरा सदस्य कोड {code} है।",
              "{greet} {secretary} ji, {name} {g_bol}, mera sadasya code {code} hai.",
              "{greet} {secretary}, this is {name}; my member code is {code}."),
        ),
        L(
            V("मैंने इस पखवाड़े {litres} लीटर दूध डाला है।",
              "Maine is pakhvaade {litres} litre doodh daala hai.",
              "This fortnight I have supplied {litres} litres of milk."),
            V("{litres} लीटर नहीं, सॉरी, {litres} ही चढ़ा है रजिस्टर में।",
              "{litres} litre nahin, sorry, {litres} hi chadha hai register mein.",
              "Not {litres} litres — sorry, {litres} is what is entered in the register."),
        ),
        L(
            V("{code} पर फ़ैट {fat1} आता है हमेशा, पर इस बार {fat2} लिखा गया है।",
              "{code} par fat {fat1} aata hai hamesha, par is baar {fat2} likha gaya hai.",
              "On {code} the fat always comes to {fat1}, but this time {fat2} has been recorded."),
            V("{fat2} फ़ैट पर पैसा बना है, जबकि {litres} लीटर दूध {fat1} का था।",
              "{fat2} fat par paisa bana hai, jabki {litres} litre doodh {fat1} ka tha.",
              "The payment was worked out at {fat2} fat, whereas the {litres} litres were {fat1}."),
        ),
        L(
            V("रेट {rate} रुपये लीटर बनता है, यानी कुल {total}।",
              "Rate {rate} rupaye litre banta hai, yaani kul {total}.",
              "The rate works out to {rate} rupees a litre, making {total} in all."),
            V("मिले सिर्फ़ {paid}, जबकि {total} बनने चाहिए थे।",
              "Mile sirf {paid}, jabki {total} banne chaahiye the.",
              "Only {paid} has come, whereas it should have been {total}."),
        ),
        L(
            V("मेरे पास {cows} भैंसें हैं, और दूध में कभी पानी नहीं मिलाया।",
              "Mere paas {cows} bhainsein hain, aur doodh mein kabhi paani nahin milaaya.",
              "I have {cows} buffaloes, and I have never added water to the milk."),
            V("न मैंने कभी दूध बाहर बेचा, न {d1} को कोई शिकायत आई थी।",
              "Na maine kabhi doodh baahar becha, na {d1} ko koi shikaayat aayi thi.",
              "I have never sold milk outside, and there was no complaint on {d1} either."),
        ),
        OPT(
            V("मशीन {d1} से ही ठीक से नहीं चल रही, सबका फ़ैट कम आ रहा है।",
              "Machine {d1} se hi theek se nahin chal rahi, sabka fat kam aa raha hai.",
              "The machine has not been working properly since {d1}; everyone's fat is coming low."),
            V("{village} के और लोगों का भी यही कहना है, {d2} को सबने बात की थी।",
              "{village} ke aur logon ka bhi yahi kehna hai, {d2} ko sabne baat ki thi.",
              "Others in {village} say the same; everyone spoke about it on {d2}."),
        ),
        OPT(
            V("पैसा {bank} वाले खाते में आता है, वहीं भेज दीजिए।",
              "Paisa {bank} waale khaate mein aata hai, wahin bhej dijiye.",
              "The money comes into the {bank} account; please send it there."),
            V("मुझे {litres} लीटर का पूरा हिसाब पर्ची पर चाहिए।",
              "Mujhe {litres} litre ka poora hisaab parchi par chaahiye.",
              "I want the full account for {litres} litres on a slip."),
        ),
        OPT(
            V("चारे का ख़र्चा बढ़ गया है, और {paid} में गुज़ारा नहीं होता।",
              "Chaare ka kharcha badh gaya hai, aur {paid} mein guzaara nahin hota.",
              "The cost of fodder has gone up, and {paid} is not enough to manage on."),
            V("अगर मशीन में गड़बड़ है तो {d2} के बाद का सबका हिसाब दोबारा कीजिए।",
              "Agar machine mein gadbad hai to {d2} ke baad ka sabka hisaab dobaara kijiye.",
              "If there is a fault in the machine, redo everyone's account from after {d2}."),
        ),
        L(
            V("अगर {days} दिन में बाक़ी पैसा नहीं आया, तो मैं संघ में शिकायत {g_karunga}।",
              "Agar {days} din mein baaki paisa nahin aaya, to main sangh mein shikaayat {g_karunga}.",
              "If the remaining money does not come within {days} days, I will complain to the union."),
            V("{days} दिन में हिसाब ठीक कीजिए और {phone} पर बता दीजिए।",
              "{days} din mein hisaab theek kijiye aur {phone} par bata dijiye.",
              "Please correct the account within {days} days and tell me on {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A land record with the wrong name on it
# --------------------------------------------------------------------------

def b_land(rng):
    name, g, _ = S.gendered(rng)
    _bigha = rng.randrange(3, 20)
    d1, d2 = S.two_dates(rng, 15, 50)
    return dict(
        name=name, village=S.pick(rng, E.VILLAGE), city=S.pick(rng, E.CITY),
        father=S.person(rng, "m"), brother=S.person(rng, "m"),
        khasra=S.numeric_code(rng, 5, [2, 3]),
        bigha=small(_bigha), wbigha=small(_bigha + rng.choice([-1, 1, 2])),
        d1=d1, d2=d2,
        patwari=S.person(rng, "m"), phone=S.phone(rng),
        months=small(rng.randrange(2, 13)),
        fee=num(rng.randrange(1, 11) * 50),
        days=small(rng.choice([7, 10, 15])),
        app=S.alpha_code(rng, 2, 6, [2, 3, 3]), **g)


sc_land = Scenario(
    "land_record", "A land record still in the old name",
    ["rural", "documents", "dates", "negation", "condition", "self-correction"],
    b_land,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {village} से, ज़मीन के रिकॉर्ड की बात है।",
              "{greet}, main {name} {g_bol} {village} se, zameen ke record ki baat hai.",
              "{greet}, this is {name} from {village}; this is about a land record."),
            V("{greet}, {name} {g_bol}, खतौनी में नाम नहीं चढ़ा है।",
              "{greet}, {name} {g_bol}, khatauni mein naam nahin chadha hai.",
              "{greet}, this is {name}; my name has not been entered in the land record."),
        ),
        L(
            V("ख़सरा नंबर {khasra} है, और ज़मीन {bigha} बीघा है।",
              "Khasra number {khasra} hai, aur zameen {bigha} bigha hai.",
              "The khasra number is {khasra}, and the land is {bigha} bighas."),
            V("{wbigha} बीघा ज़मीन है, नहीं, {bigha} ही है, ख़सरा {khasra} में दर्ज है।",
              "{wbigha} bigha zameen hai, nahin, {bigha} hi hai, khasra {khasra} mein darj hai.",
              "The land is {wbigha} bighas — no, it is {bigha}, recorded under khasra {khasra}."),
        ),
        L(
            V("ज़मीन {father} जी के नाम थी, उनका देहांत {d1} को हो गया था।",
              "Zameen {father} ji ke naam thi, unka dehaant {d1} ko ho gaya tha.",
              "The land was in the name of {father}, who passed away on {d1}."),
            V("{d1} के बाद नाम चढ़ना था, पर रिकॉर्ड में अब भी {father} जी ही हैं।",
              "{d1} ke baad naam chadhna tha, par record mein ab bhi {father} ji hi hain.",
              "The name was to be changed after {d1}, but the record still shows {father}."),
        ),
        L(
            V("मैंने {d2} को नामांतरण का आवेदन दिया था, नंबर {app} है।",
              "Maine {d2} ko naamaantaran ka aavedan diya tha, number {app} hai.",
              "I submitted a mutation application on {d2}; the number is {app}."),
            V("आवेदन {app} पर {fee} फ़ीस भी जमा कर दी थी {d2} को।",
              "Aavedan {app} par {fee} fees bhi jama kar di thi {d2} ko.",
              "I also paid the fee of {fee} on application {app} on {d2}."),
        ),
        L(
            V("{months} महीने हो गए, पटवारी {patwari} जी हर बार अगली तारीख़ दे देते हैं।",
              "{months} mahine ho gaye, patwari {patwari} ji har baar agli taareekh de dete hain.",
              "{months} months have passed, and the patwari, {patwari}, gives another date every time."),
            V("न कोई आपत्ति आई, न {brother} जी को कोई एतराज़ है।",
              "Na koi aapatti aayi, na {brother} ji ko koi aitraaz hai.",
              "No objection has come, and {brother} has no objection either."),
        ),
        OPT(
            V("बँटवारा घर में तय हो चुका है, {brother} जी के हिस्से की ज़मीन अलग है।",
              "Batvaara ghar mein tay ho chuka hai, {brother} ji ke hisse ki zameen alag hai.",
              "The division has been settled within the family; the share of {brother} is separate land."),
            V("मृत्यु प्रमाण पत्र और वारिसान दोनों {d2} को लगा दिए थे।",
              "Mrityu pramaan patra aur waarisaan dono {d2} ko laga diye the.",
              "I attached both the death certificate and the succession papers on {d2}."),
        ),
        OPT(
            V("{khasra} पर नाम न चढ़ने से न लोन मिल रहा है, न बीमा हो पा रहा है।",
              "{khasra} par naam na chadhne se na loan mil raha hai, na beema ho pa raha hai.",
              "Because the name is not entered on {khasra}, I can neither get a loan nor take out insurance."),
            V("{khasra} पर ही फ़सल बीमा भी करवाना है, वो भी अटका है।",
              "{khasra} par hi fasal beema bhi karvaana hai, wo bhi atka hai.",
              "The crop insurance has to be taken on {khasra} as well, and that is stuck too."),
        ),
        OPT(
            V("{patwari} जी {village} में हफ़्ते में एक बार ही आते हैं।",
              "{patwari} ji {village} mein hafte mein ek baar hi aate hain.",
              "{patwari} comes to {village} only once a week."),
            V("अगर कोई काग़ज़ और चाहिए तो {phone} पर बता दीजिए, मैं ले {g_jaunga}।",
              "Agar koi kaagaz aur chaahiye to {phone} par bata dijiye, main le {g_jaunga}.",
              "If any other paper is needed, tell me on {phone} and I will bring it."),
        ),
        L(
            V("अगर {days} दिन में नाम नहीं चढ़ा, तो मैं तहसीलदार साहब से {g_milunga}।",
              "Agar {days} din mein naam nahin chadha, to main tehsildaar saahab se {g_milunga}.",
              "If the name is not entered within {days} days, I will go and meet the tehsildar."),
            V("{days} दिन में {app} पर कार्रवाई कीजिए और {phone} पर बता दीजिए।",
              "{days} din mein {app} par kaarrvaai kijiye aur {phone} par bata dijiye.",
              "Please act on {app} within {days} days and tell me on {phone}."),
        ),
    ],
)


SCENARIOS = [sc_mandi, sc_tractor, sc_fertiliser, sc_borewell, sc_dairy,
             sc_land]


# Openers that do not begin with a greeting.
sc_mandi.lines[0].variants += [
    V("पर्ची {slip} पर {quintal} क्विंटल {crop} बेची थी, पूरा पैसा नहीं मिला।",
      "Parchi {slip} par {quintal} quintal {crop} bechi thi, poora paisa nahin mila.",
      "I sold {quintal} quintals of {crop} on slip {slip}, and the full payment has not come."),
    V("{village} से {name} {g_bol}, {trader} जी के यहाँ {left} बाक़ी हैं।",
      "{village} se {name} {g_bol}, {trader} ji ke yahaan {left} baaki hain.",
      "This is {name} from {village}; {left} is still owed by {trader}."),
]

sc_tractor.lines[0].variants += [
    V("खाता {acc} पर {penalty} की पेनल्टी लग गई, जबकि किश्त समय पर गई थी।",
      "Khaata {acc} par {penalty} ki penalty lag gayi, jabki kisht samay par gayi thi.",
      "A penalty of {penalty} has been levied on account {acc}, although the instalment went on time."),
    V("{village} से {name} {g_bol}, {loan} के ट्रैक्टर लोन पर बात करनी थी।",
      "{village} se {name} {g_bol}, {loan} ke tractor loan par baat karni thi.",
      "This is {name} from {village}; I wanted to talk about a tractor loan of {loan}."),
]

sc_fertiliser.lines[0].variants += [
    V("पर्ची {slip} पर {bags} बोरे का पैसा लिया, और मिले सिर्फ़ {got}।",
      "Parchi {slip} par {bags} bore ka paisa liya, aur mile sirf {got}.",
      "The money for {bags} bags was taken on slip {slip}, and only {got} came."),
    V("{village} से {name} {g_bol}, {shop} से ली खाद का हिसाब ग़लत है।",
      "{village} se {name} {g_bol}, {shop} se li khaad ka hisaab galat hai.",
      "This is {name} from {village}; the account for fertiliser taken from {shop} is wrong."),
]

sc_borewell.lines[0].variants += [
    V("{d1} को {cost} लेकर मोटर ठीक की थी, और {d2} से फिर बंद है।",
      "{d1} ko {cost} lekar motor theek ki thi, aur {d2} se phir band hai.",
      "You took {cost} on {d1} and repaired the motor, and since {d2} it is dead again."),
    V("{village} से {name} {g_bol}, {acres} एकड़ की {crop} पानी बिना सूख रही है।",
      "{village} se {name} {g_bol}, {acres} ekad ki {crop} paani bina sookh rahi hai.",
      "This is {name} from {village}; {acres} acres of {crop} are drying up without water."),
]

sc_dairy.lines[0].variants += [
    V("कोड {code} पर {litres} लीटर दूध का पैसा कम बना है।",
      "Code {code} par {litres} litre doodh ka paisa kam bana hai.",
      "The payment for {litres} litres of milk has been worked out short on code {code}."),
    V("{village} से {name} {g_bol}, इस बार फ़ैट {fat2} लिखा गया है।",
      "{village} se {name} {g_bol}, is baar fat {fat2} likha gaya hai.",
      "This is {name} from {village}; this time the fat has been recorded as {fat2}."),
]

sc_land.lines[0].variants += [
    V("ख़सरा {khasra} पर नाम अब तक {father} जी का ही चढ़ा है।",
      "Khasra {khasra} par naam ab tak {father} ji ka hi chadha hai.",
      "The name on khasra {khasra} still stands as that of {father}."),
    V("{village} से {name} {g_bol}, आवेदन {app} पर {months} महीने से कुछ नहीं हुआ।",
      "{village} se {name} {g_bol}, aavedan {app} par {months} mahine se kuch nahin hua.",
      "This is {name} from {village}; nothing has happened on application {app} for {months} months."),
]
