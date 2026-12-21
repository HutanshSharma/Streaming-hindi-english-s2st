# Hired help, second set: decorators, priests, car service, attestation, notary.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_decorator(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 40)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), locality=S.pick(rng, E.LOCALITY),
        relation=S.pick(rng, E.RELATION_F), city=S.pick(rng, E.CITY),
        quote=rupees(rng.choice([28000, 45000, 68000, 95000])),
        advance=rupees(rng.choice([8000, 12000, 20000])),
        guests=small(rng.choice([150, 250, 400, 600])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([5, 6, 7]), rng.choice([0, 30]), "shaam"),
        days=small(rng.choice([5, 7, 10])), **g)


sc_decorator = Scenario(
    "decoration_order", "Fixing the decoration for a wedding at home",
    ["amounts", "numbers", "times", "places", "negation", "condition"],
    b_decorator,
    [
        L(
            V("{greet}, {name} {g_bol}, सजावट का काम करवाना है।",
              "{greet}, {name} {g_bol}, sajaavat ka kaam karvaana hai.",
              "{greet}, this is {name}; I need decoration work done."),
            V("{greet}, मैं {name} {g_bol} {locality} से, {d1} को शादी है।",
              "{greet}, main {name} {g_bol} {locality} se, {d1} ko shaadi hai.",
              "{greet}, this is {name} from {locality}; there is a wedding on {d1}."),
            V("क़रीब {guests} मेहमान आएँगे, उसी हिसाब से चाहिए।",
              "Kareeb {guests} mehmaan aayenge, usi hisaab se chaahiye.",
              "About {guests} guests will come, and it should be sized for that."),
            V("{name} {g_bol}, {quote} का अनुमान आपके आदमी ने दिया था।",
              "{name} {g_bol}, {quote} ka anumaan aapke aadmi ne diya tha.",
              "This is {name}; your man gave an estimate of {quote}."),
        ),
        L(
            V("{d1} को {time} तक सब तैयार हो जाना चाहिए।",
              "{d1} ko {time} tak sab taiyaar ho jaana chaahiye.",
              "Everything should be ready by {time} on {d1}."),
            V("{guests} लोगों के लिए {quote} बताया गया था, यही रहेगा?",
              "{guests} logon ke liye {quote} bataaya gaya tha, yahi rahega?",
              "{quote} was quoted for {guests} people; will that hold?"),
        ),
        L(
            V("मेरी {relation} की शादी है, इसलिए सब अच्छा होना चाहिए।",
              "Meri {relation} ki shaadi hai, isliye sab achchha hona chaahiye.",
              "It is my {relation}'s wedding, so everything should be good."),
            V("रोशनी और फूल, दोनों इसी में शामिल रहेंगे न?",
              "Roshni aur phool, donon isi mein shaamil rahenge na?",
              "Lighting and flowers will both be included in this, will they not?"),
        ),
        OPT(
            V("{locality} में गली सँकरी है, बड़ी गाड़ी नहीं आ पाएगी।",
              "{locality} mein gali sankri hai, badi gaadi nahin aa paayegi.",
              "The lane in {locality} is narrow; a large vehicle will not get in."),
            V("सामान एक दिन पहले आ जाए तो अच्छा रहेगा।",
              "Saamaan ek din pehle aa jaaye to achchha rahega.",
              "It would be good if the material came a day earlier."),
        ),
        L(
            V("{guests} से ज़्यादा मेहमान नहीं होंगे, यह पक्का है।",
              "{guests} se zyaada mehmaan nahin honge, yah pakka hai.",
              "There will not be more than {guests} guests; that is certain."),
            V("न कोई मंच चाहिए, न कोई बड़ा दरवाज़ा।",
              "Na koi manch chaahiye, na koi bada darwaaza.",
              "No stage is needed, and no large gateway."),
        ),
        OPT(
            V("{advance} अभी दे {g_dunga}, बाक़ी काम के बाद।",
              "{advance} abhi de {g_dunga}, baaki kaam ke baad.",
              "I will pay {advance} now and the rest after the work."),
            V("बिजली का इंतज़ाम घर से ही हो जाएगा।",
              "Bijli ka intazaam ghar se hi ho jaayega.",
              "The electricity will be arranged from the house itself."),
        ),
        OPT(
            V("{d2} को एक छोटा कार्यक्रम भी है, वह भी देख लीजिए।",
              "{d2} ko ek chhota kaaryakram bhi hai, wah bhi dekh lijiye.",
              "There is a smaller function on {d2} as well; do consider that too."),
            V("उसके लिए अलग से भाव बता दीजिए।",
              "Uske liye alag se bhaav bata dijiye.",
              "Give me a separate rate for that."),
        ),
        OPT(
            V("{shop} का काम {city} में अच्छा माना जाता है।",
              "{shop} ka kaam {city} mein achchha maana jaata hai.",
              "{shop}'s work is well thought of in {city}."),
            V("इसीलिए पहले आपसे ही बात कर {g_raha} हूँ।",
              "Isiliye pehle aapse hi baat kar {g_raha} hoon.",
              "That is why I am speaking to you first."),
        ),
        L(
            V("अगर {days} दिन में तय नहीं हुआ, तो मुझे कहीं और देखना पड़ेगा।",
              "Agar {days} din mein tay nahin hua, to mujhe kahin aur dekhna padega.",
              "If this is not settled within {days} days, I will have to look elsewhere."),
            V("अगर {quote} में कुछ कम हो सके, तो मैं आज ही पक्का कर {g_dunga}।",
              "Agar {quote} mein kuch kam ho sake, to main aaj hi pakka kar {g_dunga}.",
              "If something can come off {quote}, I will confirm today itself."),
        ),
        L(
            V("कृपया {phone} पर लिखित अनुमान {ref} भिजवा दीजिए।",
              "Kripya {phone} par likhit anumaan {ref} bhijva dijiye.",
              "Please have the written estimate {ref} sent to {phone}."),
            V("तय होते ही {phone} पर ख़बर कर दीजिए।",
              "Tay hote hi {phone} par khabar kar dijiye.",
              "As soon as it is settled, let me know on {phone}."),
        ),
    ])


def b_carservice(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), city=S.pick(rng, E.CITY),
        reg=S.vehicle_reg(rng, st),
        quote=rupees(rng.choice([4500, 7200, 11000, 16000])),
        final=rupees(rng.choice([9000, 14000, 21000, 28000])),
        km=small(rng.choice([42, 58, 76, 95])),
        job=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([4, 5, 6]), rng.choice([0, 30]), "shaam"),
        days=small(rng.choice([2, 3, 5])), **g)


sc_carservice = Scenario(
    "car_service", "A car service bill far above the estimate",
    ["amounts", "numbers", "times", "digits", "negation", "self-correction"],
    b_carservice,
    [
        L(
            V("{greet}, {name} {g_bol}, गाड़ी की सर्विस का बिल ज़्यादा आया है।",
              "{greet}, {name} {g_bol}, gaadi ki service ka bill zyaada aaya hai.",
              "{greet}, this is {name}; the car service bill has come out high."),
            V("{greet}, मैं {name} {g_bol} {city} से, गाड़ी {reg} है।",
              "{greet}, main {name} {g_bol} {city} se, gaadi {reg} hai.",
              "{greet}, this is {name} from {city}; the vehicle is {reg}."),
            V("{d1} को गाड़ी दी थी, जॉब नंबर {job} है।",
              "{d1} ko gaadi di thi, job number {job} hai.",
              "I gave the vehicle in on {d1}; the job number is {job}."),
            V("{name} {g_bol}, {quote} बताया था, अब {final} माँगा जा रहा है।",
              "{name} {g_bol}, {quote} bataaya tha, ab {final} maanga ja raha hai.",
              "This is {name}; {quote} was quoted and now {final} is being asked."),
        ),
        L(
            V("गाड़ी का नंबर {reg} है और जॉब {job} पर दर्ज है।",
              "Gaadi ka number {reg} hai aur job {job} par darj hai.",
              "The vehicle number is {reg} and it is recorded under job {job}."),
            V("{d1} को पर्ची पर {quote} साफ़ लिखा गया था।",
              "{d1} ko parchi par {quote} saaf likha gaya tha.",
              "On {d1} the slip clearly said {quote}."),
        ),
        L(
            V("गाड़ी सिर्फ़ {km} हज़ार किलोमीटर चली है, बड़ा काम नहीं बनता।",
              "Gaadi sirf {km} hazaar kilometre chali hai, bada kaam nahin banta.",
              "The car has run only {km} thousand kilometres; no major work is due."),
            V("{final} कहा, नहीं, सॉरी, उससे भी कुछ ज़्यादा बताया गया।",
              "{final} kaha, nahin, sorry, usse bhi kuch zyaada bataaya gaya.",
              "{final} was said — no, sorry, somewhat more than that was quoted."),
        ),
        OPT(
            V("जो भी अतिरिक्त काम करना था, पहले पूछना चाहिए था।",
              "Jo bhi atirikt kaam karna tha, pehle poochhna chaahiye tha.",
              "Whatever extra work was to be done should have been asked about first."),
            V("मुझे एक बार भी फ़ोन नहीं किया गया।",
              "Mujhe ek baar bhi phone nahin kiya gaya.",
              "I was not rung even once."),
        ),
        L(
            V("{reg} में न कोई दुर्घटना हुई, न कोई बड़ी ख़राबी थी।",
              "{reg} mein na koi durghatna hui, na koi badi kharaabi thi.",
              "{reg} has had no accident, and there was no major fault."),
            V("सिर्फ़ नियमित सर्विस के लिए दी थी, और कुछ नहीं।",
              "Sirf niyamit service ke liye di thi, aur kuch nahin.",
              "I gave it only for a routine service, nothing more."),
        ),
        OPT(
            V("पुराने पुर्ज़े वापस माँगे, वे भी नहीं दिए गए।",
              "Puraane purze waapas maange, we bhi nahin diye gaye.",
              "I asked for the old parts back, and they were not given either."),
            V("बिल में हर चीज़ अलग से लिखी होनी चाहिए।",
              "Bill mein har cheez alag se likhi honi chaahiye.",
              "Every item should be written separately on the bill."),
        ),
        OPT(
            V("{time} तक गाड़ी तैयार होने की बात हुई थी।",
              "{time} tak gaadi taiyaar hone ki baat hui thi.",
              "It was said the car would be ready by {time}."),
            V("वह भी दो दिन बाद तैयार हुई।",
              "Wah bhi do din baad taiyaar hui.",
              "Even that took two more days."),
        ),
        OPT(
            V("{quote} मैं आज ही दे {g_dunga}, उसमें कोई दिक़्क़त नहीं।",
              "{quote} main aaj hi de {g_dunga}, usmein koi dikkat nahin.",
              "I will pay {quote} today; there is no problem with that."),
            V("बाक़ी रक़म का ब्योरा काग़ज़ पर दिखा दीजिए।",
              "Baaki rakam ka byora kaagaz par dikha dijiye.",
              "Show me the breakdown of the rest on paper."),
        ),
        L(
            V("अगर {days} दिन में हिसाब साफ़ नहीं हुआ, तो मैं शिकायत कर {g_dunga}।",
              "Agar {days} din mein hisaab saaf nahin hua, to main shikaayat kar {g_dunga}.",
              "If the account is not cleared within {days} days, I will complain."),
            V("अगर {quote} पर बात बन जाए, तो मैं गाड़ी ले {g_jaunga}।",
              "Agar {quote} par baat ban jaaye, to main gaadi le {g_jaunga}.",
              "If it is settled at {quote}, I will take the car away."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {job} पर क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki {job} par kya tay hua.",
              "Please tell me on {phone} what has been settled on {job}."),
            V("ब्योरा तैयार हो तो {phone} पर भेज दीजिए।",
              "Byora taiyaar ho to {phone} par bhej dijiye.",
              "If the breakdown is ready, send it to {phone}."),
        ),
    ])


def b_attest(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, school=S.pick(rng, E.SCHOOL), city=S.pick(rng, E.CITY),
        other=S.pick(rng, E.CITY), child=S.person(rng),
        fee=rupees(rng.choice([1200, 2500, 4000, 6000])),
        papers=small(rng.choice([3, 4, 6])),
        ref=S.alpha_code(rng, 2, 7, [2, 3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 8)),
        days=small(rng.choice([7, 10, 15])), **g)


sc_attest = Scenario(
    "document_attestation", "Degree papers stuck in attestation before a visa",
    ["documents", "amounts", "numbers", "digits", "negation", "condition"],
    b_attest,
    [
        L(
            V("{greet}, {name} {g_bol}, काग़ज़ों पर मुहर लगवानी है।",
              "{greet}, {name} {g_bol}, kaagazon par muhar lagvaani hai.",
              "{greet}, this is {name}; I need papers attested."),
            V("{greet}, मैं {name} {g_bol} {city} से, आवेदन {ref} है।",
              "{greet}, main {name} {g_bol} {city} se, aavedan {ref} hai.",
              "{greet}, this is {name} from {city}; the application is {ref}."),
            V("{d1} को {papers} काग़ज़ जमा किए थे, {weeks} हफ़्ते हो गए।",
              "{d1} ko {papers} kaagaz jama kiye the, {weeks} hafte ho gaye.",
              "I submitted {papers} papers on {d1}, and {weeks} weeks have passed."),
            V("{name} {g_bol}, {child} को {other} जाना है, काग़ज़ चाहिए।",
              "{name} {g_bol}, {child} ko {other} jaana hai, kaagaz chaahiye.",
              "This is {name}; {child} has to go to {other} and needs the papers."),
        ),
        L(
            V("आवेदन संख्या {ref} है और {fee} जमा हो चुके हैं।",
              "Aavedan sankhya {ref} hai aur {fee} jama ho chuke hain.",
              "The application number is {ref} and {fee} has been paid."),
            V("{school} की डिग्री समेत {papers} काग़ज़ दिए थे।",
              "{school} ki degree samet {papers} kaagaz diye the.",
              "I gave {papers} papers including the degree from {school}."),
        ),
        L(
            V("{other} का वीज़ा {d2} तक लगना है, उससे पहले चाहिए।",
              "{other} ka visa {d2} tak lagna hai, usse pehle chaahiye.",
              "The visa for {other} has to be stamped by {d2}, so they are needed before that."),
            V("बिना मुहर के वहाँ कोई काग़ज़ नहीं लेगा।",
              "Bina muhar ke wahaan koi kaagaz nahin lega.",
              "Without the attestation nobody there will accept the papers."),
        ),
        OPT(
            V("{child} का दाख़िला पहले ही हो चुका है।",
              "{child} ka daakhila pehle hi ho chuka hai.",
              "{child}'s admission has already been confirmed."),
            V("सिर्फ़ यही काग़ज़ बाक़ी रह गए हैं।",
              "Sirf yahi kaagaz baaki reh gaye hain.",
              "Only these papers remain."),
        ),
        L(
            V("{ref} में न कोई काग़ज़ कम है, न कोई जानकारी ग़लत है।",
              "{ref} mein na koi kaagaz kam hai, na koi jaankaari galat hai.",
              "On {ref} no paper is missing and no information is wrong."),
            V("सब मूल काग़ज़ ही जमा किए थे, नक़ल नहीं।",
              "Sab mool kaagaz hi jama kiye the, nakal nahin.",
              "I submitted all originals, not copies."),
        ),
        OPT(
            V("{city} के दफ़्तर में हर बार कल कहा जाता है।",
              "{city} ke daftar mein har baar kal kaha jaata hai.",
              "At the office in {city} I am told tomorrow every time."),
            V("पोर्टल पर स्थिति भी नहीं बदल रही।",
              "Portal par sthiti bhi nahin badal rahi.",
              "The status on the portal is not changing either."),
        ),
        OPT(
            V("{fee} और लगे तो भी ठीक है, बस काम हो जाए।",
              "{fee} aur lage to bhi theek hai, bas kaam ho jaaye.",
              "Even if {fee} more is payable that is fine, so long as it gets done."),
            V("मैं ख़ुद आकर ले {g_jaunga}, डाक का इंतज़ार नहीं कर {g_sakta}।",
              "Main khud aakar le {g_jaunga}, daak ka intazaar nahin kar {g_sakta}.",
              "I will come and collect them myself; I cannot wait for the post."),
        ),
        OPT(
            V("मूल काग़ज़ वापस मिलने चाहिए, यह सबसे ज़रूरी है।",
              "Mool kaagaz waapas milne chaahiye, yah sabse zaroori hai.",
              "The originals must come back; that matters most."),
            V("{papers} में से एक भी खो गया तो दोबारा नहीं बनेगा।",
              "{papers} mein se ek bhi kho gaya to dobaara nahin banega.",
              "If even one of the {papers} is lost, it cannot be made again."),
        ),
        L(
            V("अगर {days} दिन में काग़ज़ नहीं मिले, तो {d2} निकल जाएगी।",
              "Agar {days} din mein kaagaz nahin mile, to {d2} nikal jaayegi.",
              "If the papers do not come within {days} days, {d2} will go past."),
            V("अगर {ref} पर कुछ और चाहिए, तो {phone} पर बता दीजिए।",
              "Agar {ref} par kuch aur chaahiye, to {phone} par bata dijiye.",
              "If anything more is needed for {ref}, tell me on {phone}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} कब तक निपटेगा।",
              "Kripya {phone} par bata dijiye ki {ref} kab tak niptega.",
              "Please tell me on {phone} by when {ref} will be done."),
            V("तैयार होते ही {phone} पर ख़बर कर दीजिए।",
              "Taiyaar hote hi {phone} par khabar kar dijiye.",
              "As soon as they are ready, let me know on {phone}."),
        ),
    ])


def b_priest(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 35)
    return dict(
        name=name, locality=S.pick(rng, E.LOCALITY), city=S.pick(rng, E.CITY),
        relation=S.pick(rng, E.RELATION_M), sweet=S.pick(rng, E.SWEET),
        dakshina=rupees(rng.choice([2100, 3100, 5100, 7100])),
        saman=rupees(rng.choice([1500, 2500, 4000])),
        people=small(rng.choice([15, 25, 40, 60])),
        ref=S.numeric_code(rng, 5, [5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([7, 8, 9]), rng.choice([0, 30]), "subah"),
        hours=small(rng.choice([2, 3, 4])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_priest = Scenario(
    "ceremony_booking", "Booking a priest for a housewarming",
    ["times", "amounts", "numbers", "names", "negation", "condition"],
    b_priest,
    [
        L(
            V("{greet}, {name} {g_bol}, गृह प्रवेश की पूजा करवानी है।",
              "{greet}, {name} {g_bol}, grih pravesh ki pooja karvaani hai.",
              "{greet}, this is {name}; I need a housewarming ceremony done."),
            V("{greet}, मैं {name} {g_bol} {locality} से, {d1} को कार्यक्रम है।",
              "{greet}, main {name} {g_bol} {locality} se, {d1} ko kaaryakram hai.",
              "{greet}, this is {name} from {locality}; the function is on {d1}."),
            V("{time} से शुरू करना है, मुहूर्त वही बताया गया है।",
              "{time} se shuru karna hai, muhurt wahi bataaya gaya hai.",
              "It has to start at {time}; that is the auspicious time given."),
            V("{name} {g_bol}, क़रीब {people} लोग रहेंगे।",
              "{name} {g_bol}, kareeb {people} log rahenge.",
              "This is {name}; about {people} people will be there."),
        ),
        L(
            V("{d1} को {time} से {hours} घंटे का कार्यक्रम रहेगा।",
              "{d1} ko {time} se {hours} ghante ka kaaryakram rahega.",
              "On {d1} the ceremony will run {hours} hours from {time}."),
            V("दक्षिणा {dakshina} सुनी है, यही सही है?",
              "Dakshina {dakshina} suni hai, yahi sahi hai?",
              "I hear the dakshina is {dakshina}; is that right?"),
        ),
        L(
            V("पूजा का सामान आप लाएँगे या हमें लाना होगा?",
              "Pooja ka saamaan aap laayenge ya hamein laana hoga?",
              "Will you bring the materials for the ceremony, or should we?"),
            V("अगर हम लाएँ, तो क़रीब {saman} का ख़र्च बैठेगा।",
              "Agar hum laayen, to kareeb {saman} ka kharch baithega.",
              "If we bring them, it will cost about {saman}."),
        ),
        OPT(
            V("मेरे {relation} भी {city} से आ रहे हैं।",
              "Mere {relation} bhi {city} se aa rahe hain.",
              "My {relation} is also coming from {city}."),
            V("उनके पहुँचने के बाद ही शुरू करना ठीक रहेगा।",
              "Unke pahunchne ke baad hi shuru karna theek rahega.",
              "It would be right to start only after they arrive."),
        ),
        L(
            V("{people} से ज़्यादा लोग नहीं होंगे, जगह भी छोटी है।",
              "{people} se zyaada log nahin honge, jagah bhi chhoti hai.",
              "There will not be more than {people} people; the space is small too."),
            V("न कोई हवन कुंड बना है, न बड़ी तैयारी है।",
              "Na koi havan kund bana hai, na badi taiyaari hai.",
              "No fire pit has been built, and there is no elaborate preparation."),
        ),
        OPT(
            V("प्रसाद में {sweet} रखेंगे, वही सबको पसंद है।",
              "Prasaad mein {sweet} rakhenge, wahi sabko pasand hai.",
              "We will have {sweet} for the prasad; everyone likes it."),
            V("खाने का इंतज़ाम भी घर पर ही रहेगा।",
              "Khaane ka intazaam bhi ghar par hi rahega.",
              "The food will also be arranged at home."),
        ),
        OPT(
            V("{locality} तक आने में आपको दिक़्क़त तो नहीं होगी?",
              "{locality} tak aane mein aapko dikkat to nahin hogi?",
              "Will you have any trouble coming as far as {locality}?"),
            V("गाड़ी भेज {g_sakta}, अगर कहें।",
              "Gaadi bhej {g_sakta}, agar kahen.",
              "I can send a vehicle, if you wish."),
        ),
        OPT(
            V("{hours} घंटे से ज़्यादा लगे तो भी कोई बात नहीं।",
              "{hours} ghante se zyaada lage to bhi koi baat nahin.",
              "If it takes more than {hours} hours, that is no matter."),
            V("बस {time} का मुहूर्त न निकले, यही ध्यान रहे।",
              "Bas {time} ka muhurt na nikle, yahi dhyaan rahe.",
              "Only let the auspicious time of {time} not be missed."),
        ),
        L(
            V("अगर {d1} को आप व्यस्त हों, तो अभी बता दीजिए।",
              "Agar {d1} ko aap vyast hon, to abhi bata dijiye.",
              "If you are busy on {d1}, please tell me now."),
            V("अगर {dakshina} पर तय हो जाए, तो मैं {days} दिन पहले याद दिला {g_dunga}।",
              "Agar {dakshina} par tay ho jaaye, to main {days} din pehle yaad dila {g_dunga}.",
              "If it is settled at {dakshina}, I will remind you {days} days in advance."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि सामान की सूची क्या रहेगी।",
              "Kripya {phone} par bata dijiye ki saamaan ki soochi kya rahegi.",
              "Please tell me on {phone} what the list of materials will be."),
            V("तय होते ही {phone} पर ख़बर कर दीजिए।",
              "Tay hote hi {phone} par khabar kar dijiye.",
              "As soon as it is settled, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_decorator, sc_carservice, sc_attest, sc_priest]
