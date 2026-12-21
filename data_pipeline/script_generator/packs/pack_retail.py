# Shops and trades: tailoring, printing, furniture, spectacles, daily delivery.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_tailor(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), locality=S.pick(rng, E.LOCALITY),
        relation=S.pick(rng, E.RELATION_F),
        charge=rupees(rng.choice([450, 700, 1100, 1800])),
        advance=rupees(rng.choice([200, 400, 600])),
        pieces=small(rng.choice([2, 3, 4, 6])),
        slip=S.numeric_code(rng, 5, [5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([5, 6, 7]), rng.choice([0, 30]), "shaam"),
        days=small(rng.choice([2, 3, 5])), **g)


sc_tailor = Scenario(
    "tailoring_order", "Clothes stitched for a function and not ready in time",
    ["amounts", "numbers", "times", "digits", "negation", "condition"],
    b_tailor,
    [
        L(
            V("{greet}, {name} {g_bol}, सिलाई के बारे में पूछना है।",
              "{greet}, {name} {g_bol}, silaai ke baare mein poochhna hai.",
              "{greet}, this is {name}; I want to ask about some stitching."),
            V("{greet}, मैं {name} {g_bol} {locality} से, पर्ची {slip} मेरी है।",
              "{greet}, main {name} {g_bol} {locality} se, parchi {slip} meri hai.",
              "{greet}, this is {name} from {locality}; slip {slip} is mine."),
            V("{d1} को {pieces} कपड़े सिलने को दिए थे।",
              "{d1} ko {pieces} kapde silne ko diye the.",
              "On {d1} I gave {pieces} garments for stitching."),
            V("{name} {g_bol}, {d2} को कार्यक्रम है, कपड़े चाहिए।",
              "{name} {g_bol}, {d2} ko kaaryakram hai, kapde chaahiye.",
              "This is {name}; there is a function on {d2} and the clothes are needed."),
        ),
        L(
            V("पर्ची संख्या {slip} है और {pieces} कपड़े दर्ज हैं।",
              "Parchi sankhya {slip} hai aur {pieces} kapde darj hain.",
              "The slip number is {slip} and {pieces} garments are recorded."),
            V("सिलाई {charge} तय हुई थी, {advance} उसी दिन दे {g_chuka} हूँ।",
              "Silaai {charge} tay hui thi, {advance} usi din de {g_chuka} hoon.",
              "The stitching was settled at {charge}, and I paid {advance} that day."),
        ),
        L(
            V("{d1} को ही कहा गया था कि हफ़्ते भर में हो जाएगा।",
              "{d1} ko hi kaha gaya tha ki hafte bhar mein ho jaayega.",
              "On {d1} itself I was told it would be done within a week."),
            V("अब तक एक भी कपड़ा तैयार नहीं हुआ है।",
              "Ab tak ek bhi kapda taiyaar nahin hua hai.",
              "So far not a single garment is ready."),
        ),
        OPT(
            V("मेरी {relation} की शादी में पहनने हैं, इसलिए ज़रूरी है।",
              "Meri {relation} ki shaadi mein pehanne hain, isliye zaroori hai.",
              "They are to be worn at my {relation}'s wedding, so it matters."),
            V("{d2} के बाद इनका कोई मतलब नहीं रह जाएगा।",
              "{d2} ke baad inka koi matlab nahin reh jaayega.",
              "After {d2} they will be of no use at all."),
        ),
        L(
            V("मैंने न नाप बदलवाई, न कपड़ा देर से दिया।",
              "Maine na naap badalvaai, na kapda der se diya.",
              "I did not change the measurements, nor give the cloth late."),
            V("{slip} पर जो तारीख़ लिखी थी, वह निकल चुकी है।",
              "{slip} par jo taareekh likhi thi, wah nikal chuki hai.",
              "The date written on {slip} has already gone past."),
        ),
        OPT(
            V("{shop} पर {time} को गया था, दुकान बंद मिली।",
              "{shop} par {time} ko gaya tha, dukaan band mili.",
              "I went to {shop} at {time} and found it shut."),
            V("फ़ोन भी दो बार किया, किसी ने नहीं उठाया।",
              "Phone bhi do baar kiya, kisi ne nahin uthaaya.",
              "I rang twice as well, and nobody picked up."),
        ),
        OPT(
            V("अगर {pieces} में से दो भी तैयार हो जाएँ, तो काम चल जाएगा।",
              "Agar {pieces} mein se do bhi taiyaar ho jaayen, to kaam chal jaayega.",
              "If even two of the {pieces} are ready, it will do."),
            V("बाक़ी बाद में ले {g_lunga}, कोई जल्दी नहीं।",
              "Baaki baad mein le {g_lunga}, koi jaldi nahin.",
              "I will take the rest later; there is no hurry for those."),
        ),
        OPT(
            V("{charge} पूरा दे {g_dunga}, पैसे की कोई बात नहीं।",
              "{charge} poora de {g_dunga}, paise ki koi baat nahin.",
              "I will pay the full {charge}; money is not the issue."),
            V("{locality} में और भी दर्ज़ी हैं, पर आपका काम अच्छा लगता है।",
              "{locality} mein aur bhi darzi hain, par aapka kaam achchha lagta hai.",
              "There are other tailors in {locality}, but I like your work."),
        ),
        L(
            V("अगर {days} दिन में तैयार न हों, तो कपड़े वापस कर दीजिए।",
              "Agar {days} din mein taiyaar na hon, to kapde waapas kar dijiye.",
              "If they are not ready within {days} days, please return the cloth."),
            V("अगर {d2} से पहले मिल जाएँ, तो कोई शिकायत नहीं रहेगी।",
              "Agar {d2} se pehle mil jaayen, to koi shikaayat nahin rahegi.",
              "If I get them before {d2}, I will have no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {slip} कब तक तैयार होगी।",
              "Kripya {phone} par bata dijiye ki {slip} kab tak taiyaar hogi.",
              "Please tell me on {phone} by when {slip} will be ready."),
            V("तैयार होते ही {phone} पर ख़बर कर दीजिए, मैं ले {g_jaunga}।",
              "Taiyaar hote hi {phone} par khabar kar dijiye, main le {g_jaunga}.",
              "As soon as it is ready, let me know on {phone} and I will collect it."),
        ),
    ])


def b_printing(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY), relative=S.person(rng),
        cards=small(rng.choice([200, 350, 500, 800])),
        rate=rupees(rng.choice([14, 18, 24, 32])),
        total=rupees(rng.choice([4800, 7200, 11000])),
        advance=rupees(rng.choice([1000, 2000, 3000])),
        order=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([3, 5, 7])), **g)


sc_printing = Scenario(
    "wedding_cards", "Wedding cards printed with a name spelled wrong",
    ["amounts", "numbers", "names", "digits", "negation", "self-correction"],
    b_printing,
    [
        L(
            V("{greet}, {name} {g_bol}, छपे हुए कार्डों में ग़लती निकली है।",
              "{greet}, {name} {g_bol}, chhape hue cardon mein galti nikli hai.",
              "{greet}, this is {name}; a mistake has turned up in the printed cards."),
            V("{greet}, मैं {name} {g_bol} {locality} से, ऑर्डर {order} है।",
              "{greet}, main {name} {g_bol} {locality} se, order {order} hai.",
              "{greet}, this is {name} from {locality}; the order is {order}."),
            V("{d1} को {cards} कार्ड छपने को दिए थे।",
              "{d1} ko {cards} card chhapne ko diye the.",
              "On {d1} I gave {cards} cards for printing."),
            V("{name} {g_bol}, {relative} का नाम ग़लत छप गया है।",
              "{name} {g_bol}, {relative} ka naam galat chhap gaya hai.",
              "This is {name}; {relative}'s name has been printed wrongly."),
        ),
        L(
            V("ऑर्डर संख्या {order} है और {cards} कार्ड छपने थे।",
              "Order sankhya {order} hai aur {cards} card chhapne the.",
              "The order number is {order} and {cards} cards were to be printed."),
            V("भाव {rate} प्रति कार्ड था, कुल {total} बने था।",
              "Bhaav {rate} prati card tha, kul {total} bane the.",
              "The rate was {rate} a card, coming to {total} in all."),
        ),
        L(
            V("{relative} का नाम एक अक्षर ग़लत छपा है, बाक़ी सब ठीक है।",
              "{relative} ka naam ek akshar galat chhapa hai, baaki sab theek hai.",
              "One letter in {relative}'s name is printed wrongly; everything else is fine."),
            V("नाम {relative} लिखवाया था, नहीं, सॉरी, स्पेलिंग अलग है।",
              "Naam {relative} likhvaaya tha, nahin, sorry, spelling alag hai.",
              "I had {relative} written down — no, sorry, the spelling is different."),
        ),
        OPT(
            V("{advance} दे {g_chuka} हूँ, बाक़ी उठाते समय देना था।",
              "{advance} de {g_chuka} hoon, baaki uthaate samay dena tha.",
              "I have paid {advance}, and the rest was to be paid on collection."),
            V("{d2} से कार्ड बाँटने शुरू करने हैं, समय कम है।",
              "{d2} se card baantne shuru karne hain, samay kam hai.",
              "The cards have to start going out from {d2}; there is little time."),
        ),
        L(
            V("मैंने लिखकर दिया था, कोई बात ज़ुबानी नहीं कही।",
              "Maine likhkar diya tha, koi baat zubaani nahin kahi.",
              "I gave it in writing and said nothing by word of mouth."),
            V("{order} के साथ वह काग़ज़ अब भी लगा हुआ है।",
              "{order} ke saath wah kaagaz ab bhi laga hua hai.",
              "That paper is still attached to {order}."),
        ),
        OPT(
            V("नमूना दिखाया गया था, पर उसमें यह नाम था ही नहीं।",
              "Namoona dikhaaya gaya tha, par usmein yah naam tha hi nahin.",
              "A sample was shown, but this name was not on it at all."),
            V("अगर पहले दिखा देते, तो मैं वहीं ठीक करवा {g_leta}।",
              "Agar pehle dikha dete, to main wahin theek karva {g_leta}.",
              "Had it been shown earlier, I would have had it corrected right there."),
        ),
        OPT(
            V("{cards} में से कम से कम आधे तो दोबारा छपने चाहिए।",
              "{cards} mein se kam se kam aadhe to dobaara chhapne chaahiye.",
              "At least half of the {cards} should be reprinted."),
            V("बाक़ी दूर के रिश्तेदारों को भेज {g_dunga}।",
              "Baaki door ke rishtedaaron ko bhej {g_dunga}.",
              "The rest I will send to distant relatives."),
        ),
        OPT(
            V("{city} में इतनी जल्दी दूसरा छापाख़ाना मिलना मुश्किल है।",
              "{city} mein itni jaldi doosra chhaapaakhaana milna mushkil hai.",
              "Finding another press this quickly in {city} would be hard."),
            V("इसीलिए आपसे ही ठीक करवाना {g_chahta}।",
              "Isiliye aapse hi theek karvaana {g_chahta}.",
              "That is why I want it put right by you."),
        ),
        L(
            V("अगर {days} दिन में दोबारा नहीं छपे, तो {total} का कोई मतलब नहीं।",
              "Agar {days} din mein dobaara nahin chhape, to {total} ka koi matlab nahin.",
              "If they are not reprinted within {days} days, {total} will have been wasted."),
            V("अगर आधे कार्ड ठीक छप जाएँ, तो मैं बाक़ी पैसा दे {g_dunga}।",
              "Agar aadhe card theek chhap jaayen, to main baaki paisa de {g_dunga}.",
              "If half the cards are printed correctly, I will pay the rest."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {order} कब तक ठीक होगा।",
              "Kripya {phone} par bata dijiye ki {order} kab tak theek hoga.",
              "Please tell me on {phone} by when {order} will be put right."),
            V("छपते ही {phone} पर ख़बर कर दीजिए, मैं आ {g_jaunga}।",
              "Chhapte hi {phone} par khabar kar dijiye, main aa {g_jaunga}.",
              "As soon as they are printed, let me know on {phone} and I will come."),
        ),
    ])


def b_spectacles(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), hospital=S.pick(rng, E.HOSPITAL),
        locality=S.pick(rng, E.LOCALITY), relation=S.pick(rng, E.RELATION_M),
        cost=rupees(rng.choice([1800, 2800, 4200, 6500])),
        advance=rupees(rng.choice([500, 1000, 1500])),
        bill=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 7)),
        days=small(rng.choice([3, 5, 7])),
        time=clock(rng.choice([11, 12, 1]), rng.choice([0, 30]), "dopahar"), **g)


sc_spectacles = Scenario(
    "spectacles_order", "Spectacles made to a number that does not match the prescription",
    ["amounts", "organisations", "times", "digits", "negation", "condition"],
    b_spectacles,
    [
        L(
            V("{greet}, {name} {g_bol}, चश्मे में दिक़्क़त आ रही है।",
              "{greet}, {name} {g_bol}, chashme mein dikkat aa rahi hai.",
              "{greet}, this is {name}; there is trouble with the spectacles."),
            V("{greet}, मैं {name} {g_bol} {locality} से, बिल {bill} मेरा है।",
              "{greet}, main {name} {g_bol} {locality} se, bill {bill} mera hai.",
              "{greet}, this is {name} from {locality}; bill {bill} is mine."),
            V("{d1} को चश्मा बनवाया था, {cost} दिए था।",
              "{d1} ko chashma banvaaya tha, {cost} diye the.",
              "I had the spectacles made on {d1} and paid {cost}."),
            V("{name} {g_bol}, पहनते ही सिर में दर्द होने लगता है।",
              "{name} {g_bol}, pehante hi sir mein dard hone lagta hai.",
              "This is {name}; the moment I wear them my head starts aching."),
        ),
        L(
            V("बिल संख्या {bill} है और {cost} का भुगतान हो चुका है।",
              "Bill sankhya {bill} hai aur {cost} ka bhugtaan ho chuka hai.",
              "The bill number is {bill} and {cost} has been paid."),
            V("{hospital} का पर्चा आपको {d1} को ही दिया था।",
              "{hospital} ka parcha aapko {d1} ko hi diya tha.",
              "I gave you the prescription from {hospital} on {d1} itself."),
        ),
        L(
            V("{weeks} हफ़्ते से पहनने की कोशिश कर {g_raha} हूँ, आदत नहीं पड़ रही।",
              "{weeks} hafte se pehanne ki koshish kar {g_raha} hoon, aadat nahin pad rahi.",
              "I have been trying to wear them for {weeks} weeks and cannot get used to them."),
            V("दूर का साफ़ दिखता है, पर पास का धुंधला रहता है।",
              "Door ka saaf dikhta hai, par paas ka dhundhla rehta hai.",
              "Distance is clear, but near vision stays blurred."),
        ),
        OPT(
            V("मेरे {relation} को भी यही लगा कि नंबर ठीक नहीं है।",
              "Mere {relation} ko bhi yahi laga ki number theek nahin hai.",
              "My {relation} also felt the number was not right."),
            V("{d2} को {hospital} में दोबारा जाँच करवा {g_lunga}।",
              "{d2} ko {hospital} mein dobaara jaanch karva {g_lunga}.",
              "I will have it checked again at {hospital} on {d2}."),
        ),
        L(
            V("न चश्मा कहीं गिरा, न किसी ने उसे मोड़ा।",
              "Na chashma kahin gira, na kisi ne use moda.",
              "The spectacles have not been dropped, and nobody has bent them."),
            V("{bill} पर जो नंबर लिखा है, वह पर्चे से नहीं मिलता।",
              "{bill} par jo number likha hai, wah parche se nahin milta.",
              "The number written on {bill} does not match the prescription."),
        ),
        OPT(
            V("{shop} पर {time} को गया था, कहा गया कि आदत पड़ जाएगी।",
              "{shop} par {time} ko gaya tha, kaha gaya ki aadat pad jaayegi.",
              "I went to {shop} at {time} and was told I would get used to them."),
            V("{weeks} हफ़्ते में आदत पड़ जानी चाहिए थी, नहीं पड़ी।",
              "{weeks} hafte mein aadat pad jaani chaahiye thi, nahin padi.",
              "I should have got used to them in {weeks} weeks, and have not."),
        ),
        OPT(
            V("फ़्रेम से कोई शिकायत नहीं है, वह ठीक बैठता है।",
              "Frame se koi shikaayat nahin hai, wah theek baithta hai.",
              "I have no complaint about the frame; it sits well."),
            V("सिर्फ़ काँच का नंबर दोबारा देखना है।",
              "Sirf kaanch ka number dobaara dekhna hai.",
              "Only the lens number needs looking at again."),
        ),
        OPT(
            V("अगर नंबर सही निकला, तो मैं कुछ नहीं कहूँगा।",
              "Agar number sahi nikla, to main kuch nahin kahoonga.",
              "If the number turns out right, I will say nothing more."),
            V("अगर ग़लत हुआ, तो काँच बदलवाने होंगे।",
              "Agar galat hua, to kaanch badalvaane honge.",
              "If it is wrong, the lenses will have to be changed."),
        ),
        L(
            V("अगर {days} दिन में जाँच नहीं हुई, तो मैं कहीं और बनवा {g_lunga}।",
              "Agar {days} din mein jaanch nahin hui, to main kahin aur banva {g_lunga}.",
              "If it is not checked within {days} days, I will have them made elsewhere."),
            V("अगर काँच बदल जाएँ, तो मैं अंतर की रक़म दे {g_dunga}।",
              "Agar kaanch badal jaayen, to main antar ki rakam de {g_dunga}.",
              "If the lenses are changed, I will pay the difference."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {bill} पर क्या हो सकता है।",
              "Kripya {phone} par bata dijiye ki {bill} par kya ho sakta hai.",
              "Please tell me on {phone} what can be done about {bill}."),
            V("जाँच का समय तय हो तो {phone} पर बता दीजिए।",
              "Jaanch ka samay tay ho to {phone} par bata dijiye.",
              "If a time for checking is fixed, tell me on {phone}."),
        ),
    ])


def b_milk(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), apartment=S.pick(rng, E.APARTMENT),
        locality=S.pick(rng, E.LOCALITY),
        litres=small(rng.choice([2, 3, 4])),
        rate=rupees(rng.choice([58, 64, 72, 80])),
        monthly=rupees(rng.choice([3600, 4800, 6200])),
        short=rupees(rng.choice([300, 500, 800])),
        ref=S.numeric_code(rng, 5, [5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([6, 7]), rng.choice([0, 30]), "subah"),
        missed=small(rng.choice([4, 6, 9])),
        days=small(rng.choice([2, 3, 5])), **g)


sc_milk = Scenario(
    "milk_delivery", "A monthly milk bill that does not match the days delivered",
    ["amounts", "numbers", "times", "digits", "negation", "self-correction"],
    b_milk,
    [
        L(
            V("{greet}, {name} {g_bol}, दूध के हिसाब में गड़बड़ है।",
              "{greet}, {name} {g_bol}, doodh ke hisaab mein gadbad hai.",
              "{greet}, this is {name}; there is an error in the milk account."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, खाता {ref} है।",
              "{greet}, main {name} {g_bol} {apartment} se, khaata {ref} hai.",
              "{greet}, this is {name} from {apartment}; the account is {ref}."),
            V("रोज़ {litres} लीटर आता है, पर बिल पूरे महीने का बना है।",
              "Roz {litres} litre aata hai, par bill poore maheene ka bana hai.",
              "{litres} litres come daily, but the bill is made for the whole month."),
            V("{name} {g_bol}, {missed} दिन दूध आया ही नहीं था।",
              "{name} {g_bol}, {missed} din doodh aaya hi nahin tha.",
              "This is {name}; on {missed} days no milk came at all."),
        ),
        L(
            V("खाता संख्या {ref} है और रोज़ {litres} लीटर तय है।",
              "Khaata sankhya {ref} hai aur roz {litres} litre tay hai.",
              "The account number is {ref} and {litres} litres a day is fixed."),
            V("भाव {rate} प्रति लीटर है, महीने का {monthly} बनना चाहिए।",
              "Bhaav {rate} prati litre hai, maheene ka {monthly} banna chaahiye.",
              "The rate is {rate} a litre, so the month should come to {monthly}."),
        ),
        L(
            V("{missed} दिन का पैसा काटा जाना चाहिए, क़रीब {short} बनता है।",
              "{missed} din ka paisa kaata jaana chaahiye, kareeb {short} banta hai.",
              "The money for {missed} days should be deducted, about {short}."),
            V("{short} कम होना चाहिए, नहीं, सॉरी, उससे थोड़ा ज़्यादा बनता है।",
              "{short} kam hona chaahiye, nahin, sorry, usse thoda zyaada banta hai.",
              "{short} should come off — no, sorry, it works out to slightly more."),
        ),
        OPT(
            V("{d1} से {d2} तक मैं घर पर ही था, कोई नहीं आया।",
              "{d1} se {d2} tak main ghar par hi tha, koi nahin aaya.",
              "From {d1} to {d2} I was at home, and nobody came."),
            V("गेट पर रजिस्टर में भी उन दिनों की एंट्री नहीं है।",
              "Gate par register mein bhi un dinon ki entry nahin hai.",
              "The register at the gate has no entry for those days either."),
        ),
        L(
            V("मैंने न कभी दूध लौटाया, न कभी पैसा देर से दिया।",
              "Maine na kabhi doodh lautaaya, na kabhi paisa der se diya.",
              "I have never sent milk back, and never paid late."),
            V("{ref} पर पिछले महीनों का हिसाब बिलकुल साफ़ रहा है।",
              "{ref} par pichhle maheenon ka hisaab bilkul saaf raha hai.",
              "The account on {ref} has been perfectly clear in past months."),
        ),
        OPT(
            V("{time} तक दूध आ जाना चाहिए, कई दिन देर से आया।",
              "{time} tak doodh aa jaana chaahiye, kai din der se aaya.",
              "The milk should come by {time}, and on several days it came late."),
            V("देर से आने पर बच्चों को बिना दूध भेजना पड़ा।",
              "Der se aane par bachchon ko bina doodh bhejna pada.",
              "When it came late, the children had to be sent off without milk."),
        ),
        OPT(
            V("{locality} में और लोगों का भी यही कहना है।",
              "{locality} mein aur logon ka bhi yahi kehna hai.",
              "Others in {locality} say the same thing."),
            V("{shop} से बात की तो कहा गया कि आदमी बदल गया है।",
              "{shop} se baat ki to kaha gaya ki aadmi badal gaya hai.",
              "When I spoke to {shop}, I was told the man had changed."),
        ),
        OPT(
            V("{monthly} देने में कोई आपत्ति नहीं, बस हिसाब सही हो।",
              "{monthly} dene mein koi aapatti nahin, bas hisaab sahi ho.",
              "I have no objection to paying {monthly}, so long as the account is right."),
            V("अगली बार से रजिस्टर में दस्तख़त करवा लीजिए।",
              "Agli baar se register mein dastakhat karva lijiye.",
              "From next time, have a signature taken in the register."),
        ),
        L(
            V("अगर {days} दिन में हिसाब ठीक नहीं हुआ, तो मैं दूध बंद करवा {g_dunga}।",
              "Agar {days} din mein hisaab theek nahin hua, to main doodh band karva {g_dunga}.",
              "If the account is not corrected within {days} days, I will have the milk stopped."),
            V("अगर {short} कम कर दिया जाए, तो बात यहीं ख़त्म हो जाएगी।",
              "Agar {short} kam kar diya jaaye, to baat yahin khatm ho jaayegi.",
              "If {short} is taken off, the matter will end here."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या हिसाब बना।",
              "Kripya {phone} par bata dijiye ki {ref} par kya hisaab bana.",
              "Please tell me on {phone} what account has been worked out on {ref}."),
            V("सुधार होते ही {phone} पर ख़बर कर दीजिए।",
              "Sudhaar hote hi {phone} par khabar kar dijiye.",
              "As soon as it is corrected, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_tailor, sc_printing, sc_spectacles, sc_milk]
