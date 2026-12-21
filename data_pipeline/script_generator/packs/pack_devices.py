# Devices: phone repair, laptop service, installation, exchange, warranty.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_repair(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), gadget=S.pick(rng, E.GADGET),
        city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        quote=rupees(rng.choice([1800, 2600, 3800, 5200])),
        final=rupees(rng.choice([3200, 4500, 6800, 8500])),
        job=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([3, 5, 7, 10])),
        weeks=small(rng.randrange(2, 6)),
        time=clock(rng.choice([11, 12, 1]), rng.choice([0, 30]), "dopahar"), **g)


sc_repair = Scenario(
    "phone_repair", "A phone repair whose cost rose after it was opened",
    ["amounts", "products", "times", "digits", "negation", "self-correction"],
    b_repair,
    [
        L(
            V("{greet}, {name} {g_bol}, फ़ोन की मरम्मत को लेकर बात करनी है।",
              "{greet}, {name} {g_bol}, phone ki marammat ko lekar baat karni hai.",
              "{greet}, this is {name}; I need to talk about a phone repair."),
            V("{greet}, मैं {name} {g_bol} {locality} से, जॉब नंबर {job} है।",
              "{greet}, main {name} {g_bol} {locality} se, job number {job} hai.",
              "{greet}, this is {name} from {locality}; the job number is {job}."),
            V("{d1} को {gadget} मरम्मत के लिए दिया था।",
              "{d1} ko {gadget} marammat ke liye diya tha.",
              "I gave the {gadget} in for repair on {d1}."),
            V("{name} {g_bol}, {quote} बताया गया था, अब {final} माँगा जा रहा है।",
              "{name} {g_bol}, {quote} bataaya gaya tha, ab {final} maanga ja raha hai.",
              "This is {name}; {quote} was quoted, and now {final} is being asked for."),
        ),
        L(
            V("जॉब नंबर {job} है और {gadget} आपके पास ही है।",
              "Job number {job} hai aur {gadget} aapke paas hi hai.",
              "The job number is {job} and the {gadget} is still with you."),
            V("{d1} को पर्ची पर {quote} साफ़ लिखा गया था।",
              "{d1} ko parchi par {quote} saaf likha gaya tha.",
              "On {d1} the slip clearly said {quote}."),
        ),
        L(
            V("अब कहा जा रहा है कि {final} लगेंगे, यह मंज़ूर नहीं।",
              "Ab kaha ja raha hai ki {final} lagenge, yah manzoor nahin.",
              "Now I am told it will cost {final}, which I do not accept."),
            V("{quote} कहा था, नहीं, सॉरी, उससे भी थोड़ा कम बताया गया था।",
              "{quote} kaha tha, nahin, sorry, usse bhi thoda kam bataaya gaya tha.",
              "{quote} was said — no, sorry, slightly less than that had been quoted."),
        ),
        OPT(
            V("{weeks} हफ़्ते से फ़ोन के बिना काम चला {g_raha} हूँ।",
              "{weeks} hafte se phone ke bina kaam chala {g_raha} hoon.",
              "I have been managing without the phone for {weeks} weeks."),
            V("{d2} को ज़रूरी कॉल आनी हैं, तब तक चाहिए।",
              "{d2} ko zaroori call aani hain, tab tak chaahiye.",
              "Important calls are expected on {d2}, so I need it by then."),
        ),
        L(
            V("मैंने न फ़ोन कहीं गिराया, न पानी में डाला।",
              "Maine na phone kahin giraaya, na paani mein daala.",
              "I did not drop the phone anywhere, and did not put it in water."),
            V("{job} पर सिर्फ़ स्क्रीन की शिकायत लिखी गई थी।",
              "{job} par sirf screen ki shikaayat likhi gayi thi.",
              "Only a screen complaint was written on {job}."),
        ),
        OPT(
            V("अब कहा जाता है कि अंदर का पुर्ज़ा भी ख़राब है।",
              "Ab kaha jaata hai ki andar ka purza bhi kharaab hai.",
              "Now I am told an internal part is faulty as well."),
            V("यह बात {d1} को खोलते समय क्यों नहीं बताई गई?",
              "Yah baat {d1} ko kholte samay kyon nahin bataai gayi?",
              "Why was that not said when it was opened on {d1}?"),
        ),
        OPT(
            V("{shop} पर {time} को गया था, कोई सीधा जवाब नहीं मिला।",
              "{shop} par {time} ko gaya tha, koi seedha jawaab nahin mila.",
              "I went to {shop} at {time} and got no straight answer."),
            V("पुराना पुर्ज़ा भी वापस माँगा, वह भी नहीं दिया गया।",
              "Puraana purza bhi waapas maanga, wah bhi nahin diya gaya.",
              "I asked for the old part back as well, and that was not given either."),
        ),
        OPT(
            V("अगर {final} ही लगने हैं, तो मैं फ़ोन वैसे ही ले {g_lunga}।",
              "Agar {final} hi lagne hain, to main phone waise hi le {g_lunga}.",
              "If it really is to cost {final}, I will take the phone back as it is."),
            V("{city} में और भी दुकानें हैं, वहाँ दिखा {g_lunga}।",
              "{city} mein aur bhi dukaanen hain, wahaan dikha {g_lunga}.",
              "There are other shops in {city}, and I will show it there."),
        ),
        L(
            V("अगर {days} दिन में फ़ोन नहीं मिला, तो मैं शिकायत कर {g_dunga}।",
              "Agar {days} din mein phone nahin mila, to main shikaayat kar {g_dunga}.",
              "If I do not get the phone within {days} days, I will complain."),
            V("अगर {quote} पर काम हो जाए, तो मैं आज ही ले {g_jaunga}।",
              "Agar {quote} par kaam ho jaaye, to main aaj hi le {g_jaunga}.",
              "If the work is done at {quote}, I will collect it today itself."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {job} पर क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki {job} par kya tay hua.",
              "Please tell me on {phone} what has been decided on {job}."),
            V("फ़ोन तैयार होते ही {phone} पर ख़बर कर दीजिए।",
              "Phone taiyaar hote hi {phone} par khabar kar dijiye.",
              "As soon as the phone is ready, let me know on {phone}."),
        ),
    ])


def b_install(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 16)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), appliance=S.pick(rng, E.APPLIANCE),
        apartment=S.pick(rng, E.APARTMENT), locality=S.pick(rng, E.LOCALITY),
        price=rupees(rng.choice([24000, 36000, 48000, 62000])),
        charge=rupees(rng.choice([800, 1200, 1800])),
        order=S.alpha_code(rng, 2, 8, [2, 4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([10, 11]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([2, 3, 5, 7])),
        visits=small(rng.choice([2, 3, 4])), **g)


sc_install = Scenario(
    "appliance_install", "An appliance delivered but not installed",
    ["organisations", "amounts", "times", "digits", "negation", "condition"],
    b_install,
    [
        L(
            V("{greet}, {name} {g_bol}, सामान की फ़िटिंग को लेकर बात करनी है।",
              "{greet}, {name} {g_bol}, saamaan ki fitting ko lekar baat karni hai.",
              "{greet}, this is {name}; I need to talk about an installation."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, ऑर्डर {order} है।",
              "{greet}, main {name} {g_bol} {apartment} se, order {order} hai.",
              "{greet}, this is {name} from {apartment}; the order is {order}."),
            V("{d1} को {appliance} आ गया था, पर लगाने कोई नहीं आया।",
              "{d1} ko {appliance} aa gaya tha, par lagaane koi nahin aaya.",
              "The {appliance} arrived on {d1}, but nobody came to fit it."),
            V("{name} {g_bol}, {price} का सामान डिब्बे में ही पड़ा है।",
              "{name} {g_bol}, {price} ka saamaan dibbe mein hi pada hai.",
              "This is {name}; goods worth {price} are still lying in the carton."),
        ),
        L(
            V("ऑर्डर संख्या {order} है और {appliance} {d1} को पहुँचा था।",
              "Order sankhya {order} hai aur {appliance} {d1} ko pahuncha tha.",
              "The order number is {order} and the {appliance} arrived on {d1}."),
            V("{price} का पूरा भुगतान पहले ही हो चुका है।",
              "{price} ka poora bhugtaan pehle hi ho chuka hai.",
              "The full payment of {price} has already been made."),
        ),
        L(
            V("फ़िटिंग का {charge} अलग से माँगा जा रहा है, यह पहले नहीं बताया था।",
              "Fitting ka {charge} alag se maanga ja raha hai, yah pehle nahin bataaya tha.",
              "{charge} is being asked separately for fitting, which was not mentioned before."),
            V("{visits} बार तारीख़ दी गई, हर बार कोई नहीं आया।",
              "{visits} baar taareekh di gayi, har baar koi nahin aaya.",
              "A date was given {visits} times, and nobody came on any of them."),
        ),
        OPT(
            V("{d2} को घर में मेहमान आ रहे हैं, तब तक लग जाना चाहिए।",
              "{d2} ko ghar mein mehmaan aa rahe hain, tab tak lag jaana chaahiye.",
              "Guests are coming on {d2}, so it should be fitted by then."),
            V("{apartment} में जगह भी ख़ाली कर रखी है।",
              "{apartment} mein jagah bhi khaali kar rakhi hai.",
              "I have even cleared the space for it in {apartment}."),
        ),
        L(
            V("मैंने न डिब्बा खोला, न किसी बाहरी आदमी से छुआ।",
              "Maine na dibba khola, na kisi baahari aadmi se chhua.",
              "I have not opened the carton, nor let any outsider touch it."),
            V("{order} पर फ़िटिंग मुफ़्त लिखी थी, यह मैंने पढ़ा था।",
              "{order} par fitting muft likhi thi, yah maine padha tha.",
              "Free fitting was written on {order}; I read it myself."),
        ),
        OPT(
            V("{time} तक रोज़ इंतज़ार {g_karta} हूँ, फिर दफ़्तर निकलना पड़ता है।",
              "{time} tak roz intazaar {g_karta} hoon, phir daftar nikalna padta hai.",
              "I wait until {time} every day, and then have to leave for the office."),
            V("एक बार समय पक्का कर दीजिए, मैं छुट्टी ले {g_lunga}।",
              "Ek baar samay pakka kar dijiye, main chhutti le {g_lunga}.",
              "Fix a time once and for all, and I will take leave."),
        ),
        OPT(
            V("{company} का नंबर मिलाओ तो शिकायत संख्या दे दी जाती है।",
              "{company} ka number milaao to shikaayat sankhya de di jaati hai.",
              "Ring {company}'s number and you are simply given a complaint number."),
            V("आगे उस शिकायत का क्या हुआ, कोई नहीं बताता।",
              "Aage us shikaayat ka kya hua, koi nahin bataata.",
              "What became of that complaint afterwards, nobody says."),
        ),
        OPT(
            V("{charge} देने को तैयार हूँ, अगर पहले बता दिया जाता।",
              "{charge} dene ko taiyaar hoon, agar pehle bata diya jaata.",
              "I would be willing to pay {charge}, had it been stated up front."),
            V("{locality} में बाक़ी लोगों से मुफ़्त में लगाया गया है।",
              "{locality} mein baaki logon se muft mein lagaaya gaya hai.",
              "For others in {locality} it has been fitted free."),
        ),
        L(
            V("अगर {days} दिन में कोई नहीं आया, तो मैं सामान लौटा {g_dunga}।",
              "Agar {days} din mein koi nahin aaya, to main saamaan lauta {g_dunga}.",
              "If nobody comes within {days} days, I will return the goods."),
            V("अगर {time} पर आदमी आ जाए, तो आज ही काम हो जाएगा।",
              "Agar {time} par aadmi aa jaaye, to aaj hi kaam ho jaayega.",
              "If a man comes at {time}, the work will be done today itself."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {order} पर कब आएँगे।",
              "Kripya {phone} par bata dijiye ki {order} par kab aayenge.",
              "Please tell me on {phone} when you will come for {order}."),
            V("आदमी चलते ही {phone} पर एक कॉल कर दीजिए।",
              "Aadmi chalte hi {phone} par ek call kar dijiye.",
              "As soon as the man sets off, give me a call on {phone}."),
        ),
    ])


def b_exchange(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), appliance=S.pick(rng, E.APPLIANCE),
        gadget=S.pick(rng, E.GADGET), city=S.pick(rng, E.CITY),
        promised=rupees(rng.choice([6000, 9000, 12000, 15000])),
        given=rupees(rng.choice([2500, 4000, 6500])),
        price=rupees(rng.choice([28000, 42000, 56000])),
        bill=S.numeric_code(rng, 7, [3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        years=small(rng.choice([2, 3, 4, 5])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_exchange = Scenario(
    "exchange_offer", "An exchange value cut after the old device was taken",
    ["amounts", "products", "organisations", "digits", "negation", "self-correction"],
    b_exchange,
    [
        L(
            V("{greet}, {name} {g_bol}, एक्सचेंज की क़ीमत को लेकर शिकायत है।",
              "{greet}, {name} {g_bol}, exchange ki keemat ko lekar shikaayat hai.",
              "{greet}, this is {name}; I have a complaint about an exchange value."),
            V("{greet}, मैं {name} {g_bol} {city} से, बिल {bill} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, bill {bill} mera hai.",
              "{greet}, this is {name} from {city}; bill {bill} is mine."),
            V("{d1} को पुराना {gadget} देकर नया {appliance} लिया था।",
              "{d1} ko puraana {gadget} dekar naya {appliance} liya tha.",
              "On {d1} I gave in an old {gadget} and took a new {appliance}."),
            V("{name} {g_bol}, {promised} का वादा था, मिले सिर्फ़ {given}।",
              "{name} {g_bol}, {promised} ka waada tha, mile sirf {given}.",
              "This is {name}; {promised} was promised, and only {given} was given."),
        ),
        L(
            V("बिल संख्या {bill} है और नए सामान की क़ीमत {price} थी।",
              "Bill sankhya {bill} hai aur naye saamaan ki keemat {price} thi.",
              "The bill number is {bill} and the new item cost {price}."),
            V("एक्सचेंज में {promised} लगने थे, ऐप पर यही दिखा था।",
              "Exchange mein {promised} lagne the, app par yahi dikha tha.",
              "{promised} was to be set off in exchange; that is what the app showed."),
        ),
        L(
            V("लेने आए आदमी ने {given} बताकर {gadget} उठा लिया।",
              "Lene aaye aadmi ne {given} bataakar {gadget} utha liya.",
              "The man who came quoted {given} and took the {gadget} away."),
            V("{given} कहा था, नहीं, सॉरी, उससे भी कुछ कम चढ़ाया गया।",
              "{given} kaha tha, nahin, sorry, usse bhi kuch kam chadhaaya gaya.",
              "{given} was said — no, sorry, even less than that was credited."),
        ),
        OPT(
            V("{gadget} सिर्फ़ {years} साल पुराना था, हालत अच्छी थी।",
              "{gadget} sirf {years} saal puraana tha, haalat achchhi thi.",
              "The {gadget} was only {years} years old and in good condition."),
            V("स्क्रीन पर एक भी खरोंच नहीं थी, यह आदमी ने भी माना था।",
              "Screen par ek bhi kharonch nahin thi, yah aadmi ne bhi maana tha.",
              "There was not a single scratch on the screen, and the man admitted it."),
        ),
        L(
            V("मैंने न हालत छिपाई, न कोई पुर्ज़ा बदलवाया था।",
              "Maine na haalat chhupaai, na koi purza badalvaaya tha.",
              "I did not hide the condition, and I had not had any part replaced."),
            V("{bill} पर जो शर्तें थीं, सब पूरी की हैं।",
              "{bill} par jo sharten theen, sab poori ki hain.",
              "Whatever conditions were on {bill}, I have met them all."),
        ),
        OPT(
            V("{shop} पर गया तो कहा गया कि ऐप वाले तय करते हैं।",
              "{shop} par gaya to kaha gaya ki app waale tay karte hain.",
              "When I went to {shop} I was told the app side decides."),
            V("ऐप वाले कहते हैं कि लेने आए आदमी की रिपोर्ट चलती है।",
              "App waale kehte hain ki lene aaye aadmi ki report chalti hai.",
              "The app side says the collecting man's report is what counts."),
        ),
        OPT(
            V("अब न {gadget} मेरे पास है, न {promised} मिले।",
              "Ab na {gadget} mere paas hai, na {promised} mile.",
              "Now I have neither the {gadget} nor the {promised}."),
            V("{price} पूरा भरना पड़ा, छूट कुछ नहीं मिली।",
              "{price} poora bharna pada, chhoot kuch nahin mili.",
              "I had to pay the full {price} and got no reduction at all."),
        ),
        OPT(
            V("अगर {gadget} वापस कर दीजिए, तो मैं {price} भर {g_dunga}।",
              "Agar {gadget} waapas kar dijiye, to main {price} bhar {g_dunga}.",
              "If you return the {gadget}, I will pay the full {price}."),
            V("या तो सामान लौटाइए, या {promised} का अंतर दीजिए।",
              "Ya to saamaan lautaaiye, ya {promised} ka antar dijiye.",
              "Either return the item, or pay the difference up to {promised}."),
        ),
        L(
            V("अगर {days} दिन में अंतर नहीं मिला, तो मैं उपभोक्ता मंच जा {g_jaunga}।",
              "Agar {days} din mein antar nahin mila, to main upbhokta manch ja {g_jaunga}.",
              "If the difference does not come within {days} days, I will go to the consumer forum."),
            V("अगर {promised} पूरा मिल जाए, तो मुझे कोई शिकायत नहीं रहेगी।",
              "Agar {promised} poora mil jaaye, to mujhe koi shikaayat nahin rahegi.",
              "If the full {promised} comes, I will have no complaint left."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {bill} पर क्या फ़ैसला हुआ।",
              "Kripya {phone} par bata dijiye ki {bill} par kya faisla hua.",
              "Please tell me on {phone} what has been decided on {bill}."),
            V("फ़ैसला होते ही {phone} पर ख़बर कर दीजिए।",
              "Faisla hote hi {phone} par khabar kar dijiye.",
              "As soon as a decision is made, let me know on {phone}."),
        ),
    ])


def b_warranty(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), gadget=S.pick(rng, E.GADGET),
        shop=S.pick(rng, E.SHOP), city=S.pick(rng, E.CITY),
        price=rupees(rng.choice([8000, 14000, 22000, 32000])),
        charge=rupees(rng.choice([1500, 2400, 3600])),
        serial=S.alpha_code(rng, 2, 9, [2, 4, 5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.choice([4, 7, 9, 11])),
        warranty=small(rng.choice([12, 18, 24])),
        days=small(rng.choice([5, 7, 10])), **g)


sc_warranty = Scenario(
    "warranty_refused", "A warranty repair refused inside the warranty period",
    ["amounts", "numbers", "organisations", "digits", "negation", "condition"],
    b_warranty,
    [
        L(
            V("{greet}, {name} {g_bol}, वारंटी में मरम्मत से मना किया जा रहा है।",
              "{greet}, {name} {g_bol}, warranty mein marammat se mana kiya ja raha hai.",
              "{greet}, this is {name}; a repair under warranty is being refused."),
            V("{greet}, मैं {name} {g_bol} {city} से, सीरियल {serial} है।",
              "{greet}, main {name} {g_bol} {city} se, serial {serial} hai.",
              "{greet}, this is {name} from {city}; the serial is {serial}."),
            V("{d1} को {gadget} {price} में ख़रीदा था।",
              "{d1} ko {gadget} {price} mein khareeda tha.",
              "I bought the {gadget} for {price} on {d1}."),
            V("{name} {g_bol}, {warranty} महीने की वारंटी थी, अभी {months} ही हुए हैं।",
              "{name} {g_bol}, {warranty} mahine ki warranty thi, abhi {months} hi hue hain.",
              "This is {name}; the warranty was {warranty} months, and only {months} have passed."),
        ),
        L(
            V("सीरियल नंबर {serial} है और {d1} का बिल मेरे पास है।",
              "Serial number {serial} hai aur {d1} ka bill mere paas hai.",
              "The serial number is {serial} and I have the bill dated {d1}."),
            V("वारंटी {warranty} महीने की थी, यह डिब्बे पर भी लिखा है।",
              "Warranty {warranty} mahine ki thi, yah dibbe par bhi likha hai.",
              "The warranty was {warranty} months, and it is written on the box too."),
        ),
        L(
            V("अब {charge} माँगे जा रहे हैं, जबकि वारंटी चालू है।",
              "Ab {charge} maange ja rahe hain, jabki warranty chaalu hai.",
              "Now {charge} is being demanded, though the warranty is still running."),
            V("कहा जा रहा है कि नुक़सान मेरी वजह से हुआ है।",
              "Kaha ja raha hai ki nuksaan meri wajah se hua hai.",
              "I am being told the damage is my own doing."),
        ),
        OPT(
            V("{gadget} घर में ही रहता है, बाहर ले {g_jaunga} भी नहीं।",
              "{gadget} ghar mein hi rehta hai, baahar le {g_jaunga} bhi nahin.",
              "The {gadget} stays at home; I do not even take it out."),
            V("{d2} को अचानक बंद हो गया, उससे पहले ठीक चल रहा था।",
              "{d2} ko achaanak band ho gaya, usse pehle theek chal raha tha.",
              "It stopped suddenly on {d2}; before that it was running fine."),
        ),
        L(
            V("न कभी गिरा, न पानी लगा, न किसी ने खोला।",
              "Na kabhi gira, na paani laga, na kisi ne khola.",
              "It never fell, never got wet, and nobody opened it."),
            V("{serial} की मुहर भी बिलकुल सही सलामत है।",
              "{serial} ki muhar bhi bilkul sahi salaamat hai.",
              "The seal on {serial} is completely intact as well."),
        ),
        OPT(
            V("{shop} से ख़रीदा था, वहाँ भी यही कहा गया।",
              "{shop} se khareeda tha, wahaan bhi yahi kaha gaya.",
              "I bought it from {shop}, and they said the same thing there."),
            V("वे कहते हैं कि कंपनी का सेवा केंद्र ही तय करेगा।",
              "We kehte hain ki company ka seva kendra hi tay karega.",
              "They say only the company's service centre can decide."),
        ),
        OPT(
            V("{company} का केंद्र घर से बहुत दूर है, दो बार जा {g_chuka} हूँ।",
              "{company} ka kendra ghar se bahut door hai, do baar ja {g_chuka} hoon.",
              "The {company} centre is far from home, and I have been twice."),
            V("हर बार पूरा दिन चला जाता है, काम कुछ नहीं होता।",
              "Har baar poora din chala jaata hai, kaam kuch nahin hota.",
              "Each time a whole day goes and nothing gets done."),
        ),
        OPT(
            V("अगर जाँच रिपोर्ट दे दीजिए, तो मैं {charge} भर {g_dunga}।",
              "Agar jaanch report de dijiye, to main {charge} bhar {g_dunga}.",
              "If you give me an inspection report, I will pay {charge}."),
            V("बिना काग़ज़ के पैसा देना ठीक नहीं लगता।",
              "Bina kaagaz ke paisa dena theek nahin lagta.",
              "Paying money without any paper does not seem right."),
        ),
        L(
            V("अगर {days} दिन में मरम्मत नहीं हुई, तो मैं शिकायत दर्ज करवा {g_dunga}।",
              "Agar {days} din mein marammat nahin hui, to main shikaayat darj karva {g_dunga}.",
              "If the repair is not done within {days} days, I will register a complaint."),
            V("अगर {warranty} महीने की वारंटी है, तो {charge} क्यों लगे?",
              "Agar {warranty} mahine ki warranty hai, to {charge} kyon lage?",
              "If the warranty is for {warranty} months, why should {charge} apply?"),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {serial} पर क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki {serial} par kya tay hua.",
              "Please tell me on {phone} what has been decided on {serial}."),
            V("मरम्मत होते ही {phone} पर ख़बर कर दीजिए।",
              "Marammat hote hi {phone} par khabar kar dijiye.",
              "As soon as the repair is done, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_repair, sc_install, sc_exchange, sc_warranty]
