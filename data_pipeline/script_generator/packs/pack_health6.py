# Health, sixth set: dialysis slots, counselling sessions, TB medicine, ward charges.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, rupees, small


def b_dialysis(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 14)
    return dict(
        name=name, city=S.pick(rng, E.CITY), hospital=S.pick(rng, E.HOSPITAL),
        relation=S.pick(rng, E.RELATION_M),
        charge=rupees(rng.choice([1200, 1800, 2500])),
        card=S.numeric_code(rng, 10, [4, 3, 3], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([6, 7]), rng.choice([0, 30]), "subah"),
        sessions=small(rng.choice([2, 3])),
        days=small(rng.choice([2, 3, 4])), **g)


sc_dialysis = Scenario(
    "dialysis_slot", "A regular dialysis slot moved without warning",
    ["organisations", "times", "amounts", "numbers", "digits", "negation"],
    b_dialysis,
    [
        L(
            V("{greet}, {name} {g_bol}, डायलिसिस का समय बदल दिया गया।",
              "{greet}, {name} {g_bol}, dialysis ka samay badal diya gaya.",
              "{greet}, this is {name}; the dialysis timing has been changed."),
            V("{greet}, मैं {name} {g_bol} {city} से, कार्ड {card} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, card {card} mera hai.",
              "{greet}, this is {name} from {city}; card {card} is mine."),
            V("{d1} को पहुँचे, तो कहा गया कि मशीन ख़ाली नहीं है।",
              "{d1} ko pahunche, to kaha gaya ki machine khaali nahin hai.",
              "When we reached on {d1}, we were told no machine was free."),
            V("{name} {g_bol}, मेरे {relation} का इलाज चल रहा है।",
              "{name} {g_bol}, mere {relation} ka ilaaj chal raha hai.",
              "This is {name}; my {relation} is under treatment."),
        ),
        L(
            V("कार्ड संख्या {card} है और {hospital} में इलाज होता है।",
              "Card sankhya {card} hai aur {hospital} mein ilaaj hota hai.",
              "The card number is {card} and the treatment is at {hospital}."),
            V("हफ़्ते में {sessions} बार आना पड़ता है।",
              "Hafte mein {sessions} baar aana padta hai.",
              "We have to come {sessions} times a week."),
        ),
        L(
            V("सुबह {time} का समय तय था।",
              "Subah {time} ka samay tay tha.",
              "The slot fixed was {time} in the morning."),
            V("हर बार {charge} भी देना पड़ता है।",
              "Har baar {charge} bhi dena padta hai.",
              "Each time {charge} also has to be paid."),
        ),
        OPT(
            V("घर से अस्पताल दो घंटे का रास्ता है।",
              "Ghar se aspataal do ghante ka raasta hai.",
              "The hospital is a two-hour journey from home."),
            V("गाड़ी पहले से बुलानी पड़ती है।",
              "Gaadi pehle se bulaani padti hai.",
              "A vehicle has to be arranged in advance."),
        ),
        L(
            V("न हमने कोई तारीख़ छोड़ी, न देर से आए।",
              "Na hamne koi taareekh chhodi, na der se aaye.",
              "We missed no date and never came late."),
            V("{card} पर सब हाज़िरी दर्ज है।",
              "{card} par sab haazri darj hai.",
              "All the attendance is recorded on {card}."),
        ),
        OPT(
            V("एक दिन छूटने से तबीयत बहुत बिगड़ जाती है।",
              "Ek din chhootne se tabeeyat bahut bigad jaati hai.",
              "Missing even one day makes the condition much worse."),
            V("पैर में सूजन आ जाती है।",
              "Pair mein soojan aa jaati hai.",
              "The legs start swelling."),
        ),
        OPT(
            V("अगर सुबह का समय न मिले, तो दोपहर का दे दीजिए।",
              "Agar subah ka samay na mile, to dopahar ka de dijiye.",
              "If a morning slot is not free, give an afternoon one."),
            V("पर पक्का समय चाहिए।",
              "Par pakka samay chaahiye.",
              "But we need a fixed slot."),
        ),
        OPT(
            V("{charge} हर बार नक़द देना पड़ता है।",
              "{charge} har baar nakad dena padta hai.",
              "{charge} has to be paid in cash every time."),
            V("सरकारी योजना में जुड़ सके, तो बता दीजिए।",
              "Sarkaari yojna mein jud sake, to bata dijiye.",
              "If it can be linked to a government scheme, do tell me."),
        ),
        L(
            V("अगर {days} दिन में समय तय नहीं हुआ, तो हमें दूसरा अस्पताल देखना पड़ेगा।",
              "Agar {days} din mein samay tay nahin hua, to hamen doosra aspataal dekhna padega.",
              "If a slot is not fixed within {days} days, we will have to look at another hospital."),
            V("अगर {d2} से पक्का समय मिल जाए, तो बहुत राहत होगी।",
              "Agar {d2} se pakka samay mil jaaye, to bahut raahat hogi.",
              "If a fixed slot comes from {d2}, it will be a great relief."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि कौन-सा समय मिल सकता है।",
              "Kripya {phone} par bata dijiye ki kaun-sa samay mil sakta hai.",
              "Please tell me on {phone} which slot can be given."),
            V("तय हो जाए तो {phone} पर ख़बर कर दीजिए।",
              "Tay ho jaaye to {phone} par khabar kar dijiye.",
              "Once fixed, let me know on {phone}."),
        ),
    ])


def b_counsel(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, city=S.pick(rng, E.CITY), hospital=S.pick(rng, E.HOSPITAL),
        fee=rupees(rng.choice([800, 1200, 1600])),
        total=rupees(rng.choice([4800, 7200, 9600])),
        ref=S.numeric_code(rng, 7, [3, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([5, 6]), rng.choice([0, 30]), "shaam"),
        sittings=small(rng.choice([4, 6, 8])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_counsel = Scenario(
    "counselling_package", "Asking about a paid course of counselling sittings",
    ["organisations", "amounts", "times", "numbers", "digits", "condition"],
    b_counsel,
    [
        L(
            V("{greet}, {name} {g_bol}, परामर्श की बैठकों के बारे में पूछना है।",
              "{greet}, {name} {g_bol}, paraamarsh ki baithakon ke baare mein poochhna hai.",
              "{greet}, this is {name}; I want to ask about counselling sittings."),
            V("{greet}, मैं {name} {g_bol} {city} से, पर्ची {ref} मेरी है।",
              "{greet}, main {name} {g_bol} {city} se, parchi {ref} meri hai.",
              "{greet}, this is {name} from {city}; slip {ref} is mine."),
            V("{d1} को {hospital} में पहली बैठक हुई थी।",
              "{d1} ko {hospital} mein pehli baithak hui thi.",
              "The first sitting was at {hospital} on {d1}."),
            V("{name} {g_bol}, डॉक्टर ने {sittings} बैठकें बताई थीं।",
              "{name} {g_bol}, doctor ne {sittings} baithaken bataai theen.",
              "This is {name}; the doctor advised {sittings} sittings."),
        ),
        L(
            V("पर्ची संख्या {ref} है और एक बैठक का {fee} है।",
              "Parchi sankhya {ref} hai aur ek baithak ka {fee} hai.",
              "The slip number is {ref} and one sitting costs {fee}."),
            V("{sittings} बैठकों का कुल {total} बनता है।",
              "{sittings} baithakon ka kul {total} banta hai.",
              "For {sittings} sittings the total comes to {total}."),
        ),
        L(
            V("शाम {time} के बाद का समय मिल सकता है या नहीं?",
              "Shaam {time} ke baad ka samay mil sakta hai ya nahin?",
              "Can a slot after {time} in the evening be given or not?"),
            V("दिन में दफ़्तर से निकलना मुश्किल है।",
              "Din mein daftar se nikalna mushkil hai.",
              "Getting away from the office during the day is hard."),
        ),
        OPT(
            V("बीमा में यह जुड़ता है या नहीं, यह भी बता दीजिए।",
              "Beema mein yah judta hai ya nahin, yah bhi bata dijiye.",
              "Do tell me whether this is covered by insurance or not."),
            V("अगर जुड़े, तो काग़ज़ चाहिए।",
              "Agar jude, to kaagaz chaahiye.",
              "If it is, I will need the papers."),
        ),
        L(
            V("न मैंने कोई बैठक छोड़ी, न समय बदला।",
              "Na maine koi baithak chhodi, na samay badla.",
              "I have missed no sitting and changed no appointment."),
            V("{ref} पर सब तारीख़ें दर्ज हैं।",
              "{ref} par sab taareekhen darj hain.",
              "All the dates are recorded on {ref}."),
        ),
        OPT(
            V("पहली बैठक से थोड़ा आराम लगा था।",
              "Pehli baithak se thoda aaraam laga tha.",
              "The first sitting brought a little relief."),
            V("इसलिए पूरा क्रम करना {g_chahta}।",
              "Isliye poora kram karna {g_chahta}.",
              "So I want to complete the whole course."),
        ),
        OPT(
            V("अगर सब बैठकें एक साथ लेने पर छूट मिलती हो, तो बता दीजिए।",
              "Agar sab baithaken ek saath lene par chhoot milti ho, to bata dijiye.",
              "If taking all the sittings together carries a discount, do tell me."),
            V("{total} एक साथ देना मुश्किल है।",
              "{total} ek saath dena mushkil hai.",
              "Paying {total} at once is hard."),
        ),
        OPT(
            V("घर में किसी को बताना नहीं चाहता।",
              "Ghar mein kisi ko bataana nahin chaahta.",
              "I do not want to tell anybody at home."),
            V("इसलिए पर्ची {phone} पर ही भेजिए।",
              "Isliye parchi {phone} par hi bhejiye.",
              "So send the slip only to {phone}."),
        ),
        L(
            V("अगर {days} दिन में समय नहीं मिला, तो क्रम टूट जाएगा।",
              "Agar {days} din mein samay nahin mila, to kram toot jaayega.",
              "If no slot comes within {days} days, the course will break."),
            V("अगर {d2} से हर हफ़्ते का समय तय हो जाए, तो मैं आता रह {g_jaunga}।",
              "Agar {d2} se har hafte ka samay tay ho jaaye, to main aata reh {g_jaunga}.",
              "If a weekly slot is fixed from {d2}, I will keep coming."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि कौन-सा दिन ख़ाली है।",
              "Kripya {phone} par bata dijiye ki kaun-sa din khaali hai.",
              "Please tell me on {phone} which day is free."),
            V("समय तय हो जाए तो {phone} पर भेज दीजिए।",
              "Samay tay ho jaaye to {phone} par bhej dijiye.",
              "Once a time is fixed, send it to {phone}."),
        ),
    ])


def b_tbmed(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 14)
    return dict(
        name=name, city=S.pick(rng, E.CITY), village=S.pick(rng, E.VILLAGE),
        hospital=S.pick(rng, E.HOSPITAL), medicine=S.pick(rng, E.MEDICINE),
        card=S.numeric_code(rng, 9, [4, 5], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        months=small(rng.choice([4, 6, 8])),
        weeks=small(rng.choice([2, 3])),
        days=small(rng.choice([2, 3, 4])), **g)


sc_tbmed = Scenario(
    "long_course_medicine", "A long treatment course interrupted by a stock shortage",
    ["organisations", "numbers", "dates", "digits", "negation", "condition"],
    b_tbmed,
    [
        L(
            V("{greet}, {name} {g_bol}, दवा का कोर्स बीच में रुक गया।",
              "{greet}, {name} {g_bol}, dawa ka course beech mein ruk gaya.",
              "{greet}, this is {name}; the course of medicine has stopped midway."),
            V("{greet}, मैं {name} {g_bol} {village} से, कार्ड {card} मेरा है।",
              "{greet}, main {name} {g_bol} {village} se, card {card} mera hai.",
              "{greet}, this is {name} from {village}; card {card} is mine."),
            V("{d1} को दवा लेने गया था, स्टॉक नहीं था।",
              "{d1} ko dawa lene gaya tha, stock nahin tha.",
              "On {d1} I went to collect the medicine and there was no stock."),
            V("{name} {g_bol}, {months} महीने का कोर्स चल रहा है।",
              "{name} {g_bol}, {months} maheene ka course chal raha hai.",
              "This is {name}; a {months}-month course is under way."),
        ),
        L(
            V("कार्ड संख्या {card} है और {hospital} से दवा मिलती है।",
              "Card sankhya {card} hai aur {hospital} se dawa milti hai.",
              "The card number is {card} and the medicine comes from {hospital}."),
            V("{medicine} रोज़ लेनी होती है, एक दिन भी नहीं छोड़नी।",
              "{medicine} roz leni hoti hai, ek din bhi nahin chhodni.",
              "{medicine} has to be taken daily, not one day missed."),
        ),
        L(
            V("{weeks} हफ़्ते की दवा बाक़ी थी, वह ख़त्म हो गई।",
              "{weeks} hafte ki dawa baaki thi, wah khatm ho gayi.",
              "{weeks} weeks worth was left, and it has run out."),
            V("अब घर में एक गोली नहीं बची।",
              "Ab ghar mein ek goli nahin bachi.",
              "Now not one tablet is left at home."),
        ),
        OPT(
            V("{village} से शहर आना रोज़ मुमकिन नहीं है।",
              "{village} se shahar aana roz mumkin nahin hai.",
              "Coming to the city from {village} every day is not possible."),
            V("बस दिन में दो बार ही चलती है।",
              "Bus din mein do baar hi chalti hai.",
              "The bus runs only twice a day."),
        ),
        L(
            V("न मैंने दवा छोड़ी, न बीच में बंद की।",
              "Na maine dawa chhodi, na beech mein band ki.",
              "I neither skipped the medicine nor stopped it midway."),
            V("{card} पर हर बार की एंट्री है।",
              "{card} par har baar ki entry hai.",
              "Every collection is entered on {card}."),
        ),
        OPT(
            V("डॉक्टर ने कहा था कि कोर्स तोड़ना ख़तरनाक है।",
              "Doctor ne kaha tha ki course todna khatarnaak hai.",
              "The doctor had said breaking the course is dangerous."),
            V("इसीलिए मैं घबरा {g_raha} हूँ।",
              "Isiliye main ghabra {g_raha} hoon.",
              "That is exactly why I am worried."),
        ),
        OPT(
            V("अगर बाज़ार से ख़रीदनी पड़े, तो बता दीजिए।",
              "Agar baazaar se khareedni pade, to bata dijiye.",
              "If it has to be bought from the market, do tell me."),
            V("पर्ची लिख दीजिए तो ख़रीद {g_lunga}।",
              "Parchi likh dijiye to khareed {g_lunga}.",
              "Write me a prescription and I will buy it."),
        ),
        OPT(
            V("{hospital} में दो बार फ़ोन किया था।",
              "{hospital} mein do baar phone kiya tha.",
              "I had rung {hospital} twice."),
            V("हर बार कहा गया कि कल आ जाइए।",
              "Har baar kaha gaya ki kal aa jaaiye.",
              "Each time I was told to come tomorrow."),
        ),
        L(
            V("अगर {days} दिन में दवा नहीं मिली, तो इलाज बिगड़ जाएगा।",
              "Agar {days} din mein dawa nahin mili, to ilaaj bigad jaayega.",
              "If the medicine does not come within {days} days, the treatment will be spoilt."),
            V("अगर {d2} को स्टॉक आ जाए, तो मैं लेने आ {g_jaunga}।",
              "Agar {d2} ko stock aa jaaye, to main lene aa {g_jaunga}.",
              "If stock comes on {d2}, I will come to collect it."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि दवा कब आएगी।",
              "Kripya {phone} par bata dijiye ki dawa kab aayegi.",
              "Please tell me on {phone} when the medicine will come."),
            V("आते ही {phone} पर ख़बर कर दीजिए।",
              "Aate hi {phone} par khabar kar dijiye.",
              "As soon as it comes, let me know on {phone}."),
        ),
    ])


def b_ward(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 16)
    return dict(
        name=name, city=S.pick(rng, E.CITY), hospital=S.pick(rng, E.HOSPITAL),
        relation=S.pick(rng, E.RELATION_F),
        quoted=rupees(rng.choice([1500, 2200, 3000])),
        billed=rupees(rng.choice([3500, 4800, 6200])),
        total=S.lakh_amount(rng, 1, 3)[0],
        ref=S.numeric_code(rng, 10, [4, 3, 3], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        nights=small(rng.choice([4, 6, 8])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_ward = Scenario(
    "ward_charges", "A hospital ward billed at a higher class than allotted",
    ["organisations", "amounts", "numbers", "digits", "negation", "self-correction"],
    b_ward,
    [
        L(
            V("{greet}, {name} {g_bol}, वार्ड का किराया ज़्यादा लगाया गया है।",
              "{greet}, {name} {g_bol}, ward ka kiraaya zyaada lagaaya gaya hai.",
              "{greet}, this is {name}; the ward charge has been billed too high."),
            V("{greet}, मैं {name} {g_bol} {city} से, बिल {ref} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, bill {ref} mera hai.",
              "{greet}, this is {name} from {city}; bill {ref} is mine."),
            V("{d1} को मेरी {relation} को {hospital} में भर्ती किया था।",
              "{d1} ko meri {relation} ko {hospital} mein bharti kiya tha.",
              "On {d1} my {relation} was admitted at {hospital}."),
            V("{name} {g_bol}, {nights} रात रहीं, किराया {quoted} तय था।",
              "{name} {g_bol}, {nights} raat raheen, kiraaya {quoted} tay tha.",
              "This is {name}; she stayed {nights} nights and the charge agreed was {quoted}."),
        ),
        L(
            V("बिल संख्या {ref} है और कुल {total} बना है।",
              "Bill sankhya {ref} hai aur kul {total} bana hai.",
              "The bill number is {ref} and the total comes to {total}."),
            V("उसमें एक रात का {billed} लगाया गया है।",
              "Usmein ek raat ka {billed} lagaaya gaya hai.",
              "In it {billed} a night has been charged."),
        ),
        L(
            V("हमें साझा वार्ड दिया गया था, निजी कमरा नहीं।",
              "Hamen saajha ward diya gaya tha, niji kamra nahin.",
              "We were given a shared ward, not a private room."),
            V("नहीं, सॉरी, पहली रात निजी था, बाक़ी साझा।",
              "Nahin, sorry, pehli raat niji tha, baaki saajha.",
              "No, sorry, the first night was private and the rest shared."),
        ),
        OPT(
            V("भर्ती की पर्ची पर वार्ड का नाम लिखा है।",
              "Bharti ki parchi par ward ka naam likha hai.",
              "The ward name is written on the admission slip."),
            V("वह मेरे पास ही है।",
              "Wah mere paas hi hai.",
              "I have it with me."),
        ),
        L(
            V("न हमने कमरा बदलवाया, न कोई अतिरिक्त सुविधा ली।",
              "Na hamne kamra badalvaaya, na koi atirikt suvidha li.",
              "We neither asked to change rooms nor took any extra facility."),
            V("{ref} पर यह जाँच लिया जाए।",
              "{ref} par yah jaanch liya jaaye.",
              "Let this be checked on {ref}."),
        ),
        OPT(
            V("बीमा कंपनी भी यही पूछ रही है।",
              "Beema company bhi yahi poochh rahi hai.",
              "The insurance company is asking the same thing."),
            V("वे {billed} पर सवाल उठा रहे हैं।",
              "Ve {billed} par sawaal utha rahe hain.",
              "They are raising a question on {billed}."),
        ),
        OPT(
            V("अगर हिसाब में ग़लती है, तो सुधार दीजिए।",
              "Agar hisaab mein galti hai, to sudhaar dijiye.",
              "If there is an error in the figures, correct it."),
            V("मैं बाक़ी पैसा तुरंत दे {g_dunga}।",
              "Main baaki paisa turant de {g_dunga}.",
              "I will pay the balance at once."),
        ),
        OPT(
            V("{total} में दवा और जाँच दोनों जुड़े हैं।",
              "{total} mein dawa aur jaanch donon jude hain.",
              "{total} includes both the medicines and the tests."),
            V("उन पर मुझे कोई शिकायत नहीं है।",
              "Un par mujhe koi shikaayat nahin hai.",
              "I have no complaint about those."),
        ),
        L(
            V("अगर {days} दिन में बिल ठीक नहीं हुआ, तो बीमा अटक जाएगा।",
              "Agar {days} din mein bill theek nahin hua, to beema atak jaayega.",
              "If the bill is not corrected within {days} days, the insurance will get stuck."),
            V("अगर {quoted} के हिसाब से बन जाए, तो {d2} तक निपटा {g_dunga}।",
              "Agar {quoted} ke hisaab se ban jaaye, to {d2} tak nipta {g_dunga}.",
              "If it is made at {quoted}, I will settle it by {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki {ref} par kya tay hua.",
              "Please tell me on {phone} what was decided on {ref}."),
            V("सुधरा बिल {phone} पर भेज दीजिए।",
              "Sudhra bill {phone} par bhej dijiye.",
              "Send the corrected bill to {phone}."),
        ),
    ])


SCENARIOS = [sc_dialysis, sc_counsel, sc_tbmed, sc_ward]
