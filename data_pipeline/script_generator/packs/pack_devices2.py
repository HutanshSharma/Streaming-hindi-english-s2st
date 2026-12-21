# Devices, second set: laptops, inverters, CCTV, printers, water heaters.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_laptop(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), gadget=S.pick(rng, E.GADGET),
        city=S.pick(rng, E.CITY), company=S.pick(rng, E.COMPANY),
        quote=rupees(rng.choice([3500, 6000, 9500, 14000])),
        final=rupees(rng.choice([8000, 12000, 18000, 24000])),
        job=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 8)),
        days=small(rng.choice([3, 5, 7])), **g)


sc_laptop = Scenario(
    "laptop_service", "A laptop held for weeks with the estimate climbing",
    ["amounts", "organisations", "numbers", "digits", "negation", "self-correction"],
    b_laptop,
    [
        L(
            V("{greet}, {name} {g_bol}, लैपटॉप की मरम्मत को लेकर बात करनी है।",
              "{greet}, {name} {g_bol}, laptop ki marammat ko lekar baat karni hai.",
              "{greet}, this is {name}; I need to talk about a laptop repair."),
            V("{greet}, मैं {name} {g_bol} {city} से, जॉब नंबर {job} है।",
              "{greet}, main {name} {g_bol} {city} se, job number {job} hai.",
              "{greet}, this is {name} from {city}; the job number is {job}."),
            V("{d1} को {gadget} मरम्मत के लिए दिया था।",
              "{d1} ko {gadget} marammat ke liye diya tha.",
              "I gave the {gadget} in for repair on {d1}."),
            V("{name} {g_bol}, {quote} बताया था, अब {final} माँगा जा रहा है।",
              "{name} {g_bol}, {quote} bataaya tha, ab {final} maanga ja raha hai.",
              "This is {name}; {quote} was quoted and now {final} is being asked."),
        ),
        L(
            V("जॉब नंबर {job} है और {weeks} हफ़्ते हो गए हैं।",
              "Job number {job} hai aur {weeks} hafte ho gaye hain.",
              "The job number is {job} and {weeks} weeks have passed."),
            V("{d1} को पर्ची पर {quote} साफ़ लिखा गया था।",
              "{d1} ko parchi par {quote} saaf likha gaya tha.",
              "On {d1} the slip clearly said {quote}."),
        ),
        L(
            V("{company} का सारा काम उसी पर होता है, बहुत दिक़्क़त हो रही है।",
              "{company} ka saara kaam usi par hota hai, bahut dikkat ho rahi hai.",
              "All my work for {company} is on it, and this is causing great difficulty."),
            V("{final} कहा, नहीं, सॉरी, उससे भी कुछ ज़्यादा बताया गया था।",
              "{final} kaha, nahin, sorry, usse bhi kuch zyaada bataaya gaya tha.",
              "{final} was said — no, sorry, somewhat more than that had been quoted."),
        ),
        OPT(
            V("हर हफ़्ते नई तारीख़ दी जाती है, काम पूरा नहीं होता।",
              "Har hafte nayi taareekh di jaati hai, kaam poora nahin hota.",
              "A new date is given every week, and the work is never finished."),
            V("{d2} तक चाहिए, उसके बाद बहुत देर हो जाएगी।",
              "{d2} tak chaahiye, uske baad bahut der ho jaayegi.",
              "I need it by {d2}; after that it will be far too late."),
        ),
        L(
            V("मैंने न कभी गिराया, न पानी लगने दिया।",
              "Maine na kabhi giraaya, na paani lagne diya.",
              "I never dropped it, nor let it get wet."),
            V("{job} पर सिर्फ़ चालू न होने की शिकायत लिखी गई थी।",
              "{job} par sirf chaalu na hone ki shikaayat likhi gayi thi.",
              "Only a complaint that it would not start was written on {job}."),
        ),
        OPT(
            V("अब कहा जाता है कि अंदर का हिस्सा भी बदलना है।",
              "Ab kaha jaata hai ki andar ka hissa bhi badalna hai.",
              "Now I am told an internal part has to be replaced too."),
            V("यह बात खोलते समय क्यों नहीं बताई गई?",
              "Yah baat kholte samay kyon nahin bataai gayi?",
              "Why was that not said when it was opened?"),
        ),
        OPT(
            V("पुराना पुर्ज़ा वापस माँगा, वह भी नहीं दिया गया।",
              "Puraana purza waapas maanga, wah bhi nahin diya gaya.",
              "I asked for the old part back, and that was not given either."),
            V("बिल में हर चीज़ अलग से लिखी होनी चाहिए।",
              "Bill mein har cheez alag se likhi honi chaahiye.",
              "Every item should be written separately on the bill."),
        ),
        OPT(
            V("अगर {final} ही लगने हैं, तो मैं वैसे ही ले {g_lunga}।",
              "Agar {final} hi lagne hain, to main waise hi le {g_lunga}.",
              "If it really is to cost {final}, I will take it back as it is."),
            V("{shop} के अलावा {city} में और भी जगह हैं।",
              "{shop} ke alaawa {city} mein aur bhi jagah hain.",
              "Apart from {shop} there are other places in {city}."),
        ),
        L(
            V("अगर {days} दिन में नहीं मिला, तो मैं शिकायत कर {g_dunga}।",
              "Agar {days} din mein nahin mila, to main shikaayat kar {g_dunga}.",
              "If I do not get it within {days} days, I will complain."),
            V("अगर {quote} पर काम हो जाए, तो मैं आज ही ले {g_jaunga}।",
              "Agar {quote} par kaam ho jaaye, to main aaj hi le {g_jaunga}.",
              "If the work is done at {quote}, I will collect it today."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {job} पर क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki {job} par kya tay hua.",
              "Please tell me on {phone} what has been settled on {job}."),
            V("तैयार होते ही {phone} पर ख़बर कर दीजिए।",
              "Taiyaar hote hi {phone} par khabar kar dijiye.",
              "As soon as it is ready, let me know on {phone}."),
        ),
    ])


def b_inverter(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), company=S.pick(rng, E.COMPANY),
        apartment=S.pick(rng, E.APARTMENT), locality=S.pick(rng, E.LOCALITY),
        price=rupees(rng.choice([14000, 22000, 32000, 45000])),
        charge=rupees(rng.choice([1200, 2000, 3200])),
        months=small(rng.choice([4, 7, 10])),
        warranty=small(rng.choice([12, 18, 24])),
        bill=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        hours=small(rng.choice([2, 3, 5])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_inverter = Scenario(
    "inverter_backup", "An inverter failing inside its warranty",
    ["amounts", "numbers", "organisations", "digits", "negation", "condition"],
    b_inverter,
    [
        L(
            V("{greet}, {name} {g_bol}, इन्वर्टर ठीक से नहीं चल रहा।",
              "{greet}, {name} {g_bol}, inverter theek se nahin chal raha.",
              "{greet}, this is {name}; the inverter is not working properly."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, बिल {bill} मेरा है।",
              "{greet}, main {name} {g_bol} {apartment} se, bill {bill} mera hai.",
              "{greet}, this is {name} from {apartment}; bill {bill} is mine."),
            V("{d1} को {price} में लिया था, {months} महीने हो गए।",
              "{d1} ko {price} mein liya tha, {months} mahine ho gaye.",
              "I bought it on {d1} for {price}, and {months} months have passed."),
            V("{name} {g_bol}, बैकअप अब सिर्फ़ {hours} घंटे रह गया है।",
              "{name} {g_bol}, backup ab sirf {hours} ghante reh gaya hai.",
              "This is {name}; the backup is now down to {hours} hours."),
        ),
        L(
            V("बिल संख्या {bill} है और वारंटी {warranty} महीने की थी।",
              "Bill sankhya {bill} hai aur warranty {warranty} mahine ki thi.",
              "The bill number is {bill} and the warranty was {warranty} months."),
            V("{months} महीने ही हुए हैं, वारंटी अभी चालू है।",
              "{months} mahine hi hue hain, warranty abhi chaalu hai.",
              "Only {months} months have passed; the warranty is still running."),
        ),
        L(
            V("पहले आठ घंटे चलता था, अब {hours} में बंद हो जाता है।",
              "Pehle aath ghante chalta tha, ab {hours} mein band ho jaata hai.",
              "Earlier it ran eight hours; now it stops in {hours}."),
            V("अब {charge} का शुल्क माँगा जा रहा है, जबकि वारंटी है।",
              "Ab {charge} ka shulk maanga ja raha hai, jabki warranty hai.",
              "Now a charge of {charge} is being asked, though it is under warranty."),
        ),
        OPT(
            V("{locality} में बिजली रोज़ जाती है, इसी के भरोसे काम चलता है।",
              "{locality} mein bijli roz jaati hai, isi ke bharose kaam chalta hai.",
              "The power goes daily in {locality}, and everything depends on this."),
            V("बच्चों की पढ़ाई भी इसी पर टिकी है।",
              "Bachchon ki padhaai bhi isi par tiki hai.",
              "The children's studies depend on it too."),
        ),
        L(
            V("न कभी ओवरलोड किया, न कोई बड़ा उपकरण जोड़ा।",
              "Na kabhi overload kiya, na koi bada upkaran joda.",
              "I never overloaded it, nor connected any large appliance."),
            V("{bill} पर जो शर्तें थीं, सब मानी हैं।",
              "{bill} par jo sharten theen, sab maani hain.",
              "I have kept every condition that was on {bill}."),
        ),
        OPT(
            V("पानी समय पर {g_dalta} {g_raha} हूँ, यह भी रिकॉर्ड में है।",
              "Paani samay par {g_dalta} {g_raha} hoon, yah bhi record mein hai.",
              "I have been topping up the water on time, and that is on record too."),
            V("आपके आदमी ने ही पिछली बार जाँच की थी।",
              "Aapke aadmi ne hi pichhli baar jaanch ki thi.",
              "Your own man inspected it last time."),
        ),
        OPT(
            V("{company} के केंद्र पर फ़ोन किया, कोई नहीं उठाता।",
              "{company} ke kendra par phone kiya, koi nahin uthaata.",
              "I rang the {company} centre and nobody picks up."),
            V("{shop} कहता है कि कंपनी ही देखेगी।",
              "{shop} kehta hai ki company hi dekhegi.",
              "{shop} says the company will have to look at it."),
        ),
        OPT(
            V("अगर बैटरी ख़राब है, तो वह बदलनी होगी।",
              "Agar battery kharaab hai, to wah badalni hogi.",
              "If the battery is faulty, it will have to be replaced."),
            V("वारंटी में है तो {charge} क्यों लगे, यही पूछ {g_raha} हूँ।",
              "Warranty mein hai to {charge} kyon lage, yahi poochh {g_raha} hoon.",
              "If it is under warranty, why should {charge} apply — that is what I am asking."),
        ),
        L(
            V("अगर {days} दिन में कोई नहीं आया, तो मैं उपभोक्ता मंच जा {g_jaunga}।",
              "Agar {days} din mein koi nahin aaya, to main upbhokta manch ja {g_jaunga}.",
              "If nobody comes within {days} days, I will go to the consumer forum."),
            V("अगर {d2} तक ठीक हो जाए, तो कोई शिकायत नहीं रहेगी।",
              "Agar {d2} tak theek ho jaaye, to koi shikaayat nahin rahegi.",
              "If it is fixed by {d2}, there will be no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {bill} पर कब आएँगे।",
              "Kripya {phone} par bata dijiye ki {bill} par kab aayenge.",
              "Please tell me on {phone} when you will come for {bill}."),
            V("आदमी भेजने से पहले {phone} पर समय बता दीजिए।",
              "Aadmi bhejne se pehle {phone} par samay bata dijiye.",
              "Before sending a man, tell me the time on {phone}."),
        ),
    ])


def b_cctv(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), company=S.pick(rng, E.COMPANY),
        locality=S.pick(rng, E.LOCALITY), city=S.pick(rng, E.CITY),
        price=rupees(rng.choice([22000, 35000, 52000])),
        charge=rupees(rng.choice([1500, 2500, 4000])),
        cameras=small(rng.choice([4, 6, 8])),
        working=small(rng.choice([1, 2, 3])),
        bill=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.choice([3, 5, 8])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_cctv = Scenario(
    "cctv_install", "Half the cameras in a shop system not recording",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_cctv,
    [
        L(
            V("{greet}, {name} {g_bol}, कैमरों में दिक़्क़त आ रही है।",
              "{greet}, {name} {g_bol}, kaimron mein dikkat aa rahi hai.",
              "{greet}, this is {name}; there is trouble with the cameras."),
            V("{greet}, मैं {name} {g_bol} {shop} से, बिल {bill} मेरा है।",
              "{greet}, main {name} {g_bol} {shop} se, bill {bill} mera hai.",
              "{greet}, this is {name} from {shop}; bill {bill} is mine."),
            V("{d1} को {cameras} कैमरे लगवाए थे, {price} दिए थे।",
              "{d1} ko {cameras} camera lagvaae the, {price} diye the.",
              "On {d1} I had {cameras} cameras installed and paid {price}."),
            V("{name} {g_bol}, अब सिर्फ़ {working} ही चल रहे हैं।",
              "{name} {g_bol}, ab sirf {working} hi chal rahe hain.",
              "This is {name}; now only {working} are working."),
        ),
        L(
            V("बिल संख्या {bill} है और {cameras} कैमरे लगे थे।",
              "Bill sankhya {bill} hai aur {cameras} camera lage the.",
              "The bill number is {bill} and {cameras} cameras were fitted."),
            V("{months} महीने ही हुए हैं, अभी वारंटी चालू है।",
              "{months} mahine hi hue hain, abhi warranty chaalu hai.",
              "Only {months} months have passed; the warranty is still running."),
        ),
        L(
            V("रिकॉर्डिंग भी पूरी नहीं हो रही, बीच में कट जाती है।",
              "Recording bhi poori nahin ho rahi, beech mein kat jaati hai.",
              "The recording does not complete either; it cuts off midway."),
            V("रात में तो कुछ दिखता ही नहीं।",
              "Raat mein to kuch dikhta hi nahin.",
              "At night nothing shows at all."),
        ),
        OPT(
            V("{shop} में नक़दी रहती है, कैमरे ज़रूरी हैं।",
              "{shop} mein nakdi rehti hai, camera zaroori hain.",
              "There is cash at {shop}, so the cameras matter."),
            V("बीमा वाले भी रिकॉर्डिंग माँगते हैं।",
              "Beema waale bhi recording maangte hain.",
              "The insurers ask for the recording too."),
        ),
        L(
            V("न किसी ने तार काटा, न कोई कैमरा हिलाया।",
              "Na kisi ne taar kaata, na koi camera hilaaya.",
              "Nobody cut a wire, and nobody moved a camera."),
            V("{bill} पर एक साल की वारंटी साफ़ लिखी है।",
              "{bill} par ek saal ki warranty saaf likhi hai.",
              "A one-year warranty is clearly written on {bill}."),
        ),
        OPT(
            V("अब {charge} का शुल्क माँगा जा रहा है।",
              "Ab {charge} ka shulk maanga ja raha hai.",
              "Now a charge of {charge} is being asked."),
            V("वारंटी में है तो यह शुल्क क्यों लगे?",
              "Warranty mein hai to yah shulk kyon lage?",
              "If it is under warranty, why should this charge apply?"),
        ),
        OPT(
            V("{company} के नंबर पर कई बार फ़ोन कर {g_chuka} हूँ।",
              "{company} ke number par kai baar phone kar {g_chuka} hoon.",
              "I have rung the {company} number several times."),
            V("हर बार शिकायत संख्या दे दी जाती है।",
              "Har baar shikaayat sankhya de di jaati hai.",
              "Every time a complaint number is given."),
        ),
        OPT(
            V("अगर हार्ड डिस्क ख़राब है, तो वह बदल दीजिए।",
              "Agar hard disk kharaab hai, to wah badal dijiye.",
              "If the hard disk is faulty, replace it."),
            V("{city} में आपका केंद्र पास ही है, आदमी भेज दीजिए।",
              "{city} mein aapka kendra paas hi hai, aadmi bhej dijiye.",
              "Your centre in {city} is close by; send a man."),
        ),
        L(
            V("अगर {days} दिन में ठीक नहीं हुआ, तो मैं शिकायत दर्ज करवा {g_dunga}।",
              "Agar {days} din mein theek nahin hua, to main shikaayat darj karva {g_dunga}.",
              "If it is not fixed within {days} days, I will register a complaint."),
            V("अगर {cameras} दोबारा चलने लगें, तो मुझे कोई शिकायत नहीं।",
              "Agar {cameras} dobaara chalne lagen, to mujhe koi shikaayat nahin.",
              "If all {cameras} start working again, I have no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {bill} पर कब आएँगे।",
              "Kripya {phone} par bata dijiye ki {bill} par kab aayenge.",
              "Please tell me on {phone} when you will come for {bill}."),
            V("आदमी चलते ही {phone} पर कॉल कर दीजिए।",
              "Aadmi chalte hi {phone} par call kar dijiye.",
              "As soon as the man sets off, call me on {phone}."),
        ),
    ])


def b_printer(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), company=S.pick(rng, E.COMPANY),
        city=S.pick(rng, E.CITY),
        price=rupees(rng.choice([1800, 2600, 3800])),
        pages=small(rng.choice([200, 350, 500])),
        got=small(rng.choice([60, 90, 140])),
        order=S.alpha_code(rng, 2, 7, [2, 3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([2, 3, 5])),
        weeks=small(rng.randrange(2, 6)), **g)


sc_printer = Scenario(
    "printer_cartridge", "A cartridge giving a fraction of the pages promised",
    ["products", "amounts", "numbers", "digits", "negation", "self-correction"],
    b_printer,
    [
        L(
            V("{greet}, {name} {g_bol}, कार्ट्रिज में दिक़्क़त निकली है।",
              "{greet}, {name} {g_bol}, cartridge mein dikkat nikli hai.",
              "{greet}, this is {name}; there is trouble with a cartridge."),
            V("{greet}, मैं {name} {g_bol} {city} से, ऑर्डर {order} है।",
              "{greet}, main {name} {g_bol} {city} se, order {order} hai.",
              "{greet}, this is {name} from {city}; the order is {order}."),
            V("{d1} को {price} में लिया था, {pages} पन्नों का वादा था।",
              "{d1} ko {price} mein liya tha, {pages} pannon ka waada tha.",
              "I bought it for {price} on {d1}, with {pages} pages promised."),
            V("{name} {g_bol}, मुश्किल से {got} पन्ने निकले हैं।",
              "{name} {g_bol}, mushkil se {got} panne nikle hain.",
              "This is {name}; barely {got} pages have come out."),
        ),
        L(
            V("ऑर्डर संख्या {order} है और डिब्बे पर {pages} लिखा है।",
              "Order sankhya {order} hai aur dibbe par {pages} likha hai.",
              "The order number is {order} and the box says {pages}."),
            V("{price} का भुगतान {d1} को ही हो गया था।",
              "{price} ka bhugtaan {d1} ko hi ho gaya tha.",
              "The payment of {price} was made on {d1} itself."),
        ),
        L(
            V("{got} पन्नों के बाद छपाई फीकी पड़ने लगी।",
              "{got} pannon ke baad chhapaai pheeki padne lagi.",
              "After {got} pages the print started going faint."),
            V("{got} निकले, नहीं, सॉरी, उससे भी कुछ कम निकले थे।",
              "{got} nikle, nahin, sorry, usse bhi kuch kam nikle the.",
              "{got} came out — no, sorry, even fewer than that had come out."),
        ),
        OPT(
            V("{company} का काम रुका पड़ा है, रोज़ छपाई चाहिए।",
              "{company} ka kaam ruka pada hai, roz chhapaai chaahiye.",
              "Work for {company} is held up; printing is needed daily."),
            V("{d2} तक काग़ज़ देने हैं, समय कम है।",
              "{d2} tak kaagaz dene hain, samay kam hai.",
              "The papers have to be given by {d2}; there is little time."),
        ),
        L(
            V("न मशीन पुरानी है, न कोई दूसरी स्याही डाली।",
              "Na machine puraani hai, na koi doosri syaahi daali.",
              "The machine is not old, and no other ink has been used."),
            V("{order} वाला डिब्बा सीलबंद ही खोला था।",
              "{order} waala dibba seelband hi khola tha.",
              "The box from {order} was opened sealed."),
        ),
        OPT(
            V("सेटिंग भी वही है जो पहले से चल रही थी।",
              "Setting bhi wahi hai jo pehle se chal rahi thi.",
              "The settings are the same as they always were."),
            V("पिछली कार्ट्रिज से पूरे {pages} निकले थे।",
              "Pichhli cartridge se poore {pages} nikle the.",
              "The previous cartridge gave the full {pages}."),
        ),
        OPT(
            V("{shop} पर दिखाया तो कहा गया कि मशीन देखनी पड़ेगी।",
              "{shop} par dikhaaya to kaha gaya ki machine dekhni padegi.",
              "When I showed it at {shop}, I was told the machine would have to be checked."),
            V("पर मशीन में कोई ख़राबी नहीं है।",
              "Par machine mein koi kharaabi nahin hai.",
              "But there is nothing wrong with the machine."),
        ),
        OPT(
            V("या तो बदल दीजिए, या {price} लौटा दीजिए।",
              "Ya to badal dijiye, ya {price} lauta dijiye.",
              "Either replace it, or return {price}."),
            V("मुझे दोनों में से कुछ भी मंज़ूर है।",
              "Mujhe donon mein se kuch bhi manzoor hai.",
              "Either is acceptable to me."),
        ),
        L(
            V("अगर {days} दिन में नहीं बदली, तो मैं कहीं और से ले {g_lunga}।",
              "Agar {days} din mein nahin badli, to main kahin aur se le {g_lunga}.",
              "If it is not replaced within {days} days, I will buy elsewhere."),
            V("अगर नई मिल जाए, तो {d2} का काम निकल जाएगा।",
              "Agar nayi mil jaaye, to {d2} ka kaam nikal jaayega.",
              "If I get a new one, the work for {d2} will get done."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {order} पर क्या करेंगे।",
              "Kripya {phone} par bata dijiye ki {order} par kya karenge.",
              "Please tell me on {phone} what you will do about {order}."),
            V("भेजते ही {phone} पर ख़बर कर दीजिए।",
              "Bhejte hi {phone} par khabar kar dijiye.",
              "As soon as it is sent, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_laptop, sc_inverter, sc_cctv, sc_printer]
