# Education, fourth set: school fees, uniforms, scholarships, degree verification.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_schoolfee(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, school=S.pick(rng, E.SCHOOL), city=S.pick(rng, E.CITY),
        child=S.person(rng),
        term=rupees(rng.choice([8000, 14000, 22000, 32000])),
        hike=rupees(rng.choice([2000, 3500, 6000])),
        fine=rupees(rng.choice([300, 500, 900])),
        cls=small(rng.randrange(3, 12)),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([5, 7, 10])), **g)


sc_schoolfee = Scenario(
    "school_fee_hike", "A school fee raised mid-year without notice",
    ["organisations", "amounts", "numbers", "digits", "negation", "self-correction"],
    b_schoolfee,
    [
        L(
            V("{greet}, {name} {g_bol}, फ़ीस को लेकर बात करनी है।",
              "{greet}, {name} {g_bol}, fees ko lekar baat karni hai.",
              "{greet}, this is {name}; I need to talk about the fees."),
            V("{greet}, मैं {name} {g_bol} {city} से, {child} कक्षा {cls} में है।",
              "{greet}, main {name} {g_bol} {city} se, {child} kaksha {cls} mein hai.",
              "{greet}, this is {name} from {city}; {child} is in class {cls}."),
            V("{d1} से फ़ीस में {hike} की बढ़ोतरी कर दी गई है।",
              "{d1} se fees mein {hike} ki badhotari kar di gayi hai.",
              "From {d1} the fee has been raised by {hike}."),
            V("{name} {g_bol}, कोई सूचना पहले नहीं दी गई थी।",
              "{name} {g_bol}, koi soochna pehle nahin di gayi thi.",
              "This is {name}; no notice was given beforehand."),
        ),
        L(
            V("रसीद संख्या {ref} है और सत्र की फ़ीस {term} थी।",
              "Raseed sankhya {ref} hai aur satra ki fees {term} thi.",
              "The receipt number is {ref} and the term fee was {term}."),
            V("अब {hike} और जोड़ दिया गया है, बीच सत्र में।",
              "Ab {hike} aur jod diya gaya hai, beech satra mein.",
              "Now {hike} more has been added, in the middle of the term."),
        ),
        L(
            V("दाख़िले के समय {term} ही बताया गया था।",
              "Daakhile ke samay {term} hi bataaya gaya tha.",
              "At the time of admission only {term} was stated."),
            V("{hike} कहा, नहीं, सॉरी, उससे भी कुछ ज़्यादा जोड़ा गया था।",
              "{hike} kaha, nahin, sorry, usse bhi kuch zyaada joda gaya tha.",
              "{hike} was said — no, sorry, somewhat more had been added."),
        ),
        OPT(
            V("देर से भरने पर {fine} जुर्माना भी लग रहा है।",
              "Der se bharne par {fine} jurmaana bhi lag raha hai.",
              "A fine of {fine} is being charged for late payment too."),
            V("{d2} तक भरने को कहा गया है, समय कम है।",
              "{d2} tak bharne ko kaha gaya hai, samay kam hai.",
              "We have been told to pay by {d2}; there is little time."),
        ),
        L(
            V("मैंने न कभी फ़ीस देर से दी, न कोई शिकायत की।",
              "Maine na kabhi fees der se di, na koi shikaayat ki.",
              "I have never paid the fee late, nor complained."),
            V("{child} की उपस्थिति भी पूरी रही है।",
              "{child} ki upasthiti bhi poori rahi hai.",
              "{child}'s attendance has been full as well."),
        ),
        OPT(
            V("{school} में बाक़ी अभिभावकों का भी यही कहना है।",
              "{school} mein baaki abhibhaavakon ka bhi yahi kehna hai.",
              "The other parents at {school} say the same thing."),
            V("सबने मिलकर प्रधानाचार्य से मिलने का सोचा है।",
              "Sabne milkar pradhaanaachaary se milne ka socha hai.",
              "We have all thought of meeting the principal together."),
        ),
        OPT(
            V("अगर बढ़ोतरी होनी ही थी, तो सत्र से पहले बताना चाहिए था।",
              "Agar badhotari honi hi thi, to satra se pehle bataana chaahiye tha.",
              "If the increase had to happen, it should have been stated before the term."),
            V("तब हम दूसरा इंतज़ाम कर {g_leta}।",
              "Tab hum doosra intazaam kar {g_leta}.",
              "Then I would have made other arrangements."),
        ),
        OPT(
            V("{hike} देने को तैयार हूँ, अगर लिखित में कारण दिया जाए।",
              "{hike} dene ko taiyaar hoon, agar likhit mein kaaran diya jaaye.",
              "I am willing to pay {hike} if a reason is given in writing."),
            V("{fine} का तो कोई सवाल ही नहीं बनता।",
              "{fine} ka to koi sawaal hi nahin banta.",
              "As for {fine}, the question does not arise."),
        ),
        L(
            V("अगर {days} दिन में कुछ तय नहीं हुआ, तो मैं शिक्षा विभाग जा {g_jaunga}।",
              "Agar {days} din mein kuch tay nahin hua, to main shiksha vibhaag ja {g_jaunga}.",
              "If nothing is settled within {days} days, I will go to the education department."),
            V("अगर {fine} हट जाए, तो मैं {d2} को {term} भर {g_dunga}।",
              "Agar {fine} hat jaaye, to main {d2} ko {term} bhar {g_dunga}.",
              "If {fine} is removed, I will pay {term} on {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki {ref} par kya tay hua.",
              "Please tell me on {phone} what has been settled on {ref}."),
            V("कुछ तय हो जाए तो {phone} पर ख़बर कर दीजिए।",
              "Kuch tay ho jaaye to {phone} par khabar kar dijiye.",
              "Once something is settled, let me know on {phone}."),
        ),
    ])


def b_uniform(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, school=S.pick(rng, E.SCHOOL), shop=S.pick(rng, E.SHOP),
        city=S.pick(rng, E.CITY), child=S.person(rng),
        total=rupees(rng.choice([2800, 4200, 6000, 8500])),
        sets=small(rng.choice([2, 3, 4])),
        cls=small(rng.randrange(3, 12)),
        order=S.numeric_code(rng, 5, [5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 7)),
        days=small(rng.choice([3, 5, 7])), **g)


sc_uniform = Scenario(
    "school_uniform", "School uniforms ordered and not delivered before term",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_uniform,
    [
        L(
            V("{greet}, {name} {g_bol}, वर्दी अब तक नहीं मिली।",
              "{greet}, {name} {g_bol}, vardi ab tak nahin mili.",
              "{greet}, this is {name}; the uniforms have still not come."),
            V("{greet}, मैं {name} {g_bol} {city} से, ऑर्डर {order} है।",
              "{greet}, main {name} {g_bol} {city} se, order {order} hai.",
              "{greet}, this is {name} from {city}; the order is {order}."),
            V("{d1} को {sets} सेट का ऑर्डर दिया था।",
              "{d1} ko {sets} set ka order diya tha.",
              "On {d1} I placed an order for {sets} sets."),
            V("{name} {g_bol}, {total} का भुगतान भी हो चुका है।",
              "{name} {g_bol}, {total} ka bhugtaan bhi ho chuka hai.",
              "This is {name}; {total} has already been paid."),
        ),
        L(
            V("ऑर्डर संख्या {order} है और {sets} सेट चाहिए थे।",
              "Order sankhya {order} hai aur {sets} set chaahiye the.",
              "The order number is {order} and {sets} sets were needed."),
            V("{child} कक्षा {cls} में है, नाप भी दे {g_chuka} हूँ।",
              "{child} kaksha {cls} mein hai, naap bhi de {g_chuka} hoon.",
              "{child} is in class {cls}, and I have given the measurements."),
        ),
        L(
            V("{school} {d2} से खुल रहा है, वर्दी के बिना नहीं भेज सकते।",
              "{school} {d2} se khul raha hai, vardi ke bina nahin bhej sakte.",
              "{school} reopens on {d2}, and she cannot be sent without a uniform."),
            V("{weeks} हफ़्ते से बस तारीख़ ही मिल रही है।",
              "{weeks} hafte se bas taareekh hi mil rahi hai.",
              "For {weeks} weeks I have been given only dates."),
        ),
        OPT(
            V("{shop} से ही लेना अनिवार्य है, यह स्कूल ने कहा था।",
              "{shop} se hi lena anivaary hai, yah school ne kaha tha.",
              "Buying from {shop} is compulsory; the school said so."),
            V("वरना मैं कहीं और से सिलवा {g_leta}।",
              "Varna main kahin aur se silva {g_leta}.",
              "Otherwise I would have had them stitched elsewhere."),
        ),
        L(
            V("मैंने न नाप बदली, न कोई नई माँग रखी।",
              "Maine na naap badli, na koi nayi maang rakhi.",
              "I did not change the measurements, nor make any new demand."),
            V("{order} पर जो तय हुआ था, वही चाहिए।",
              "{order} par jo tay hua tha, wahi chaahiye.",
              "I want exactly what was settled on {order}."),
        ),
        OPT(
            V("दुकान पर {g_jata} हूँ तो कहा जाता है कि कपड़ा नहीं आया।",
              "Dukaan par {g_jata} hoon to kaha jaata hai ki kapda nahin aaya.",
              "When I go to the shop I am told the cloth has not come."),
            V("हर बार एक हफ़्ते की और तारीख़ मिल जाती है।",
              "Har baar ek hafte ki aur taareekh mil jaati hai.",
              "Every time I am given another week's date."),
        ),
        OPT(
            V("अगर {sets} में से दो भी मिल जाएँ, तो काम चल जाएगा।",
              "Agar {sets} mein se do bhi mil jaayen, to kaam chal jaayega.",
              "If even two of the {sets} come, it will do."),
            V("बाक़ी बाद में ले {g_lunga}, कोई जल्दी नहीं।",
              "Baaki baad mein le {g_lunga}, koi jaldi nahin.",
              "I will take the rest later; there is no hurry for those."),
        ),
        OPT(
            V("{total} पूरा दे {g_chuka} हूँ, पैसे की कोई बात नहीं।",
              "{total} poora de {g_chuka} hoon, paise ki koi baat nahin.",
              "I have paid the whole {total}; money is not the issue."),
            V("बस {d2} से पहले मिल जाए, इतना काफ़ी है।",
              "Bas {d2} se pehle mil jaaye, itna kaafi hai.",
              "It just needs to come before {d2}; that is enough."),
        ),
        L(
            V("अगर {days} दिन में वर्दी नहीं मिली, तो मैं पैसा वापस माँग {g_lunga}।",
              "Agar {days} din mein vardi nahin mili, to main paisa waapas maang {g_lunga}.",
              "If the uniforms do not come within {days} days, I will ask for the money back."),
            V("अगर {d2} से पहले मिल जाए, तो कोई शिकायत नहीं रहेगी।",
              "Agar {d2} se pehle mil jaaye, to koi shikaayat nahin rahegi.",
              "If they come before {d2}, there will be no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {order} कब तक मिलेगा।",
              "Kripya {phone} par bata dijiye ki {order} kab tak milega.",
              "Please tell me on {phone} by when {order} will be ready."),
            V("तैयार होते ही {phone} पर ख़बर कर दीजिए।",
              "Taiyaar hote hi {phone} par khabar kar dijiye.",
              "As soon as they are ready, let me know on {phone}."),
        ),
    ])


def b_scholarship2(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 50)
    return dict(
        name=name, school=S.pick(rng, E.SCHOOL), bank=S.pick(rng, E.BANK),
        city=S.pick(rng, E.CITY), child=S.person(rng),
        amount=rupees(rng.choice([12000, 20000, 32000, 48000])),
        app=S.alpha_code(rng, 2, 8, [2, 4, 4], style=st),
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(3, 14)),
        marks=small(rng.randrange(68, 94)),
        days=small(rng.choice([10, 15, 21])), **g)


sc_scholarship2 = Scenario(
    "scholarship_credit", "A scholarship sanctioned but never credited",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_scholarship2,
    [
        L(
            V("{greet}, {name} {g_bol}, छात्रवृत्ति का पैसा नहीं आया।",
              "{greet}, {name} {g_bol}, chhaatravritti ka paisa nahin aaya.",
              "{greet}, this is {name}; the scholarship money has not come."),
            V("{greet}, मैं {name} {g_bol} {city} से, आवेदन {app} है।",
              "{greet}, main {name} {g_bol} {city} se, aavedan {app} hai.",
              "{greet}, this is {name} from {city}; the application is {app}."),
            V("{d1} को मंज़ूरी दिख गई थी, {months} महीने हो गए।",
              "{d1} ko manzoori dikh gayi thi, {months} mahine ho gaye.",
              "Sanction showed on {d1}, and {months} months have passed."),
            V("{name} {g_bol}, {child} को {amount} मिलने थे।",
              "{name} {g_bol}, {child} ko {amount} milne the.",
              "This is {name}; {child} was to receive {amount}."),
        ),
        L(
            V("आवेदन संख्या {app} है और रक़म {amount} की है।",
              "Aavedan sankhya {app} hai aur rakam {amount} ki hai.",
              "The application number is {app} and the amount is {amount}."),
            V("{bank} का खाता {acct} दिया था, वह चालू है।",
              "{bank} ka khaata {acct} diya tha, wah chaalu hai.",
              "I gave the {bank} account {acct}, and it is active."),
        ),
        L(
            V("{child} के {marks} प्रतिशत हैं, सब शर्तें पूरी होती हैं।",
              "{child} ke {marks} pratishat hain, sab sharten poori hoti hain.",
              "{child} has {marks} per cent, and all the conditions are met."),
            V("{school} से प्रमाणपत्र भी लगा {g_chuka} हूँ।",
              "{school} se pramaanpatra bhi laga {g_chuka} hoon.",
              "I have attached the certificate from {school} as well."),
        ),
        OPT(
            V("अगले सत्र की फ़ीस {d2} तक भरनी है।",
              "Agle satra ki fees {d2} tak bharni hai.",
              "Next term's fee has to be paid by {d2}."),
            V("उसी पैसे से भरने की सोची थी।",
              "Usi paise se bharne ki sochi thi.",
              "I had planned to pay from that very money."),
        ),
        L(
            V("{app} में न कोई काग़ज़ कम है, न कोई जानकारी ग़लत है।",
              "{app} mein na koi kaagaz kam hai, na koi jaankaari galat hai.",
              "On {app} no paper is missing and no information is wrong."),
            V("न कहीं और से कोई छात्रवृत्ति ली है।",
              "Na kahin aur se koi chhaatravritti li hai.",
              "Nor has any scholarship been taken from anywhere else."),
        ),
        OPT(
            V("{bank} से पूछा तो कहा कि उनके पास कुछ नहीं आया।",
              "{bank} se poochha to kaha ki unke paas kuch nahin aaya.",
              "When I asked {bank}, they said nothing has reached them."),
            V("पोर्टल पर स्थिति मंज़ूर ही दिख रही है।",
              "Portal par sthiti manzoor hi dikh rahi hai.",
              "The portal still shows the status as sanctioned."),
        ),
        OPT(
            V("{school} के दफ़्तर में भी पूछ {g_chuka} हूँ।",
              "{school} ke daftar mein bhi poochh {g_chuka} hoon.",
              "I have asked at the {school} office as well."),
            V("वे कहते हैं कि विभाग से ही पता चलेगा।",
              "We kehte hain ki vibhaag se hi pata chalega.",
              "They say only the department can say."),
        ),
        OPT(
            V("अगर खाता बदलना हो, तो {phone} पर बता दीजिए।",
              "Agar khaata badalna ho, to {phone} par bata dijiye.",
              "If the account has to be changed, tell me on {phone}."),
            V("नया विवरण उसी दिन भेज {g_dunga}।",
              "Naya vivaran usi din bhej {g_dunga}.",
              "I will send the new details the same day."),
        ),
        L(
            V("अगर {days} दिन में पैसा नहीं आया, तो पढ़ाई रुक जाएगी।",
              "Agar {days} din mein paisa nahin aaya, to padhaai ruk jaayegi.",
              "If the money does not come within {days} days, the schooling will stop."),
            V("अगर {d2} से पहले आ जाए, तो फ़ीस भर दी जाएगी।",
              "Agar {d2} se pehle aa jaaye, to fees bhar di jaayegi.",
              "If it comes before {d2}, the fee will be paid."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} पर पैसा कहाँ है।",
              "Kripya {phone} par bata dijiye ki {app} par paisa kahaan hai.",
              "Please tell me on {phone} where the money for {app} is."),
            V("पैसा आते ही {phone} पर ख़बर कर दीजिए।",
              "Paisa aate hi {phone} par khabar kar dijiye.",
              "As soon as the money comes, let me know on {phone}."),
        ),
    ])


def b_degree(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 40)
    return dict(
        name=name, school=S.pick(rng, E.SCHOOL), company=S.pick(rng, E.COMPANY),
        city=S.pick(rng, E.CITY),
        fee=rupees(rng.choice([500, 1000, 2000])),
        roll=S.numeric_code(rng, 8, [4, 4], style=st),
        year=small(rng.randrange(2, 12)),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 9)),
        days=small(rng.choice([7, 10, 15])), **g)


sc_degree = Scenario(
    "degree_verification", "A degree verification holding up a job offer",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_degree,
    [
        L(
            V("{greet}, {name} {g_bol}, डिग्री के सत्यापन के बारे में पूछना है।",
              "{greet}, {name} {g_bol}, degree ke satyaapan ke baare mein poochhna hai.",
              "{greet}, this is {name}; I want to ask about a degree verification."),
            V("{greet}, मैं {name} {g_bol} {city} से, रोल नंबर {roll} है।",
              "{greet}, main {name} {g_bol} {city} se, roll number {roll} hai.",
              "{greet}, this is {name} from {city}; the roll number is {roll}."),
            V("{year} साल पहले {school} से पढ़ाई पूरी की थी।",
              "{year} saal pehle {school} se padhaai poori ki thi.",
              "I finished my studies at {school} {year} years ago."),
            V("{name} {g_bol}, {company} ने सत्यापन के लिए भेजा था।",
              "{name} {g_bol}, {company} ne satyaapan ke liye bheja tha.",
              "This is {name}; {company} sent it for verification."),
        ),
        L(
            V("रोल नंबर {roll} है और {fee} शुल्क भी जमा हो चुका है।",
              "Roll number {roll} hai aur {fee} shulk bhi jama ho chuka hai.",
              "The roll number is {roll} and the {fee} has been paid."),
            V("{d1} को अनुरोध गया था, {weeks} हफ़्ते हो गए।",
              "{d1} ko anurodh gaya tha, {weeks} hafte ho gaye.",
              "The request went on {d1}, and {weeks} weeks have passed."),
        ),
        L(
            V("{company} में {d2} से काम शुरू करना है।",
              "{company} mein {d2} se kaam shuru karna hai.",
              "Work at {company} is to start from {d2}."),
            V("सत्यापन के बिना वे नियुक्ति नहीं कर सकते।",
              "Satyaapan ke bina we niyukti nahin kar sakte.",
              "Without the verification they cannot take me on."),
        ),
        OPT(
            V("अंक पत्र और डिग्री, दोनों मेरे पास मूल रूप में हैं।",
              "Ank patra aur degree, donon mere paas mool roop mein hain.",
              "I have both the marksheet and the degree in original."),
            V("ज़रूरत पड़े तो {phone} पर नक़ल भेज {g_sakta}।",
              "Zaroorat pade to {phone} par nakal bhej {g_sakta}.",
              "If needed, I can send copies to {phone}."),
        ),
        L(
            V("{roll} पर न कोई बकाया है, न कोई रोक लगी है।",
              "{roll} par na koi bakaaya hai, na koi rok lagi hai.",
              "There is nothing outstanding on {roll}, and no hold placed."),
            V("न कोई विषय छूटा, न कोई परीक्षा बाक़ी रही।",
              "Na koi vishay chhoota, na koi pareeksha baaki rahi.",
              "No subject was left, and no examination remained."),
        ),
        OPT(
            V("{school} के दफ़्तर में दो बार जा {g_chuka} हूँ।",
              "{school} ke daftar mein do baar ja {g_chuka} hoon.",
              "I have been to the {school} office twice."),
            V("हर बार कहा जाता है कि पुराना रिकॉर्ड निकालना पड़ेगा।",
              "Har baar kaha jaata hai ki puraana record nikaalna padega.",
              "Every time I am told the old record has to be dug out."),
        ),
        OPT(
            V("{year} साल पुराना रिकॉर्ड है, यह मैं {g_samajhta} हूँ।",
              "{year} saal puraana record hai, yah main {g_samajhta} hoon.",
              "It is a {year} year old record; I understand that."),
            V("पर {weeks} हफ़्ते तो बहुत होते हैं।",
              "Par {weeks} hafte to bahut hote hain.",
              "But {weeks} weeks is a very long time."),
        ),
        OPT(
            V("{fee} और लगे तो भी ठीक है, बस काम हो जाए।",
              "{fee} aur lage to bhi theek hai, bas kaam ho jaaye.",
              "Even if {fee} more is payable that is fine, so long as it gets done."),
            V("मैं ख़ुद आकर ले {g_jaunga}, अगर ज़रूरत हो।",
              "Main khud aakar le {g_jaunga}, agar zaroorat ho.",
              "I will come and collect it myself, if needed."),
        ),
        L(
            V("अगर {days} दिन में जवाब नहीं गया, तो नौकरी चली जाएगी।",
              "Agar {days} din mein jawaab nahin gaya, to naukri chali jaayegi.",
              "If no reply goes within {days} days, I will lose the job."),
            V("अगर {d2} से पहले हो जाए, तो मैं समय पर जुड़ जा {g_jaunga}।",
              "Agar {d2} se pehle ho jaaye, to main samay par jud ja {g_jaunga}.",
              "If it is done before {d2}, I will join on time."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {roll} पर कब जवाब जाएगा।",
              "Kripya {phone} par bata dijiye ki {roll} par kab jawaab jaayega.",
              "Please tell me on {phone} when the reply on {roll} will go."),
            V("भेजते ही {phone} पर ख़बर कर दीजिए।",
              "Bhejte hi {phone} par khabar kar dijiye.",
              "As soon as it is sent, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_schoolfee, sc_uniform, sc_scholarship2, sc_degree]
