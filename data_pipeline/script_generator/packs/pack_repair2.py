# Appliance repair, second set: washing machine, fridge, microwave, chimney.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, rupees, small


def b_washing(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 16)
    return dict(
        name=name, city=S.pick(rng, E.CITY), company=S.pick(rng, E.COMPANY),
        locality=S.pick(rng, E.LOCALITY),
        visit=rupees(rng.choice([350, 450, 550])),
        part=rupees(rng.choice([2200, 3400, 4800])),
        ref=S.numeric_code(rng, 10, [4, 3, 3], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([10, 11]), rng.choice([0, 30]), "subah"),
        visits=small(rng.choice([2, 3, 4])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_washing = Scenario(
    "washing_machine", "A washing machine still leaking after three visits",
    ["organisations", "amounts", "times", "numbers", "digits", "negation"],
    b_washing,
    [
        L(
            V("{greet}, {name} {g_bol}, वॉशिंग मशीन अभी भी पानी छोड़ रही है।",
              "{greet}, {name} {g_bol}, washing machine abhi bhi paani chhod rahi hai.",
              "{greet}, this is {name}; the washing machine is still leaking water."),
            V("{greet}, मैं {name} {g_bol} {city} से, शिकायत {ref} मेरी है।",
              "{greet}, main {name} {g_bol} {city} se, shikaayat {ref} meri hai.",
              "{greet}, this is {name} from {city}; complaint {ref} is mine."),
            V("{d1} को पहली शिकायत दर्ज करवाई थी।",
              "{d1} ko pehli shikaayat darj karvaayi thi.",
              "I registered the first complaint on {d1}."),
            V("{name} {g_bol}, {visits} बार आदमी आ चुका है, ठीक नहीं हुई।",
              "{name} {g_bol}, {visits} baar aadmi aa chuka hai, theek nahin hui.",
              "This is {name}; a man has come {visits} times and it is not fixed."),
        ),
        L(
            V("शिकायत संख्या {ref} है और मशीन {company} की है।",
              "Shikaayat sankhya {ref} hai aur machine {company} ki hai.",
              "The complaint number is {ref} and the machine is from {company}."),
            V("घर {locality} में है, पहली मंज़िल पर।",
              "Ghar {locality} mein hai, pehli manzil par.",
              "The house is in {locality}, on the first floor."),
        ),
        L(
            V("हर बार {visit} का आने का शुल्क लिया गया।",
              "Har baar {visit} ka aane ka shulk liya gaya.",
              "Each time a visit charge of {visit} was taken."),
            V("अब कहते हैं कि {part} का पुरज़ा डालना पड़ेगा।",
              "Ab kehte hain ki {part} ka purza daalna padega.",
              "Now they say a part worth {part} will have to be fitted."),
        ),
        OPT(
            V("नीचे वाले पड़ोसी की छत पर पानी गिर रहा है।",
              "Neeche waale padosi ki chhat par paani gir raha hai.",
              "The water is dripping onto the ceiling of the neighbour below."),
            V("वे रोज़ शिकायत करते हैं।",
              "Ve roz shikaayat karte hain.",
              "They complain every day."),
        ),
        L(
            V("न मशीन पुरानी है, न ज़्यादा चलती है।",
              "Na machine puraani hai, na zyaada chalti hai.",
              "The machine is neither old nor heavily used."),
            V("हफ़्ते में दो बार ही चलाते हैं।",
              "Hafte mein do baar hi chalaate hain.",
              "We run it only twice a week."),
        ),
        OPT(
            V("पहली बार आने वाले ने पाइप बदला था।",
              "Pehli baar aane waale ne pipe badla tha.",
              "The man who came the first time had changed the pipe."),
            V("दूसरी बार कहा कि अब ठीक है।",
              "Doosri baar kaha ki ab theek hai.",
              "The second time he said it was fine now."),
        ),
        OPT(
            V("{part} देने को तैयार हूँ, पर पक्का ठीक होना चाहिए।",
              "{part} dene ko taiyaar hoon, par pakka theek hona chaahiye.",
              "I am ready to pay {part}, but it must be fixed for good."),
            V("वरना यह पैसा भी बेकार जाएगा।",
              "Warna yah paisa bhi bekaar jaayega.",
              "Otherwise this money will also go to waste."),
        ),
        OPT(
            V("{d2} को {time} पर घर पर रह {g_sakta}।",
              "{d2} ko {time} par ghar par reh {g_sakta}.",
              "I can be at home at {time} on {d2}."),
            V("उसके बाद दफ़्तर निकल {g_jata} हूँ।",
              "Uske baad daftar nikal {g_jata} hoon.",
              "After that I leave for the office."),
        ),
        L(
            V("अगर {days} दिन में ठीक नहीं हुई, तो मैं {visit} का पैसा वापस माँग {g_lunga}।",
              "Agar {days} din mein theek nahin hui, to main {visit} ka paisa waapas maang {g_lunga}.",
              "If it is not fixed within {days} days, I will ask for the {visit} charge back."),
            V("अगर {ref} पर कोई जानकार आदमी आ जाए, तो काम बन जाएगा।",
              "Agar {ref} par koi jaankaar aadmi aa jaaye, to kaam ban jaayega.",
              "If someone who knows the work comes on {ref}, it will get done."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि आदमी कब आएगा।",
              "Kripya {phone} par bata dijiye ki aadmi kab aayega.",
              "Please tell me on {phone} when the man will come."),
            V("समय तय हो जाए तो {phone} पर संदेश भेज दीजिए।",
              "Samay tay ho jaaye to {phone} par sandesh bhej dijiye.",
              "Once a time is fixed, send a message to {phone}."),
        ),
    ])


def b_fridge(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 15)
    return dict(
        name=name, city=S.pick(rng, E.CITY), company=S.pick(rng, E.COMPANY),
        appliance=S.pick(rng, E.APPLIANCE),
        gas=rupees(rng.choice([1800, 2500, 3200])),
        ref=S.numeric_code(rng, 9, [4, 5], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        years=small(rng.choice([3, 4, 6])),
        days=small(rng.choice([2, 3, 4])), **g)


sc_fridge = Scenario(
    "fridge_cooling", "A fridge that stopped cooling just after a gas charge",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_fridge,
    [
        L(
            V("{greet}, {name} {g_bol}, फ़्रिज ने ठंडा करना बंद कर दिया।",
              "{greet}, {name} {g_bol}, fridge ne thanda karna band kar diya.",
              "{greet}, this is {name}; the fridge has stopped cooling."),
            V("{greet}, मैं {name} {g_bol} {city} से, शिकायत {ref} मेरी है।",
              "{greet}, main {name} {g_bol} {city} se, shikaayat {ref} meri hai.",
              "{greet}, this is {name} from {city}; complaint {ref} is mine."),
            V("{d1} को आपके आदमी ने गैस भरी थी।",
              "{d1} ko aapke aadmi ne gas bhari thi.",
              "On {d1} your man had filled the gas."),
            V("{name} {g_bol}, {gas} लिए थे, और अब फिर वही हालत है।",
              "{name} {g_bol}, {gas} liye the, aur ab phir wahi haalat hai.",
              "This is {name}; {gas} was charged, and now it is the same state again."),
        ),
        L(
            V("शिकायत संख्या {ref} है और फ़्रिज {company} का है।",
              "Shikaayat sankhya {ref} hai aur fridge {company} ka hai.",
              "The complaint number is {ref} and the fridge is a {company} one."),
            V("उम्र {years} साल है, पहले कभी दिक़्क़त नहीं हुई।",
              "Umar {years} saal hai, pehle kabhi diqqat nahin hui.",
              "It is {years} years old and never gave trouble before."),
        ),
        L(
            V("ऊपर का हिस्सा थोड़ा ठंडा है, नीचे कुछ नहीं।",
              "Oopar ka hissa thoda thanda hai, neeche kuch nahin.",
              "The upper part is slightly cold, below there is nothing."),
            V("दूध और सब्ज़ी दोनों ख़राब हो गए।",
              "Doodh aur sabzi donon kharaab ho gaye.",
              "Both the milk and the vegetables have gone bad."),
        ),
        OPT(
            V("घर में {appliance} भी है, वह ठीक चल रहा है।",
              "Ghar mein {appliance} bhi hai, wah theek chal raha hai.",
              "There is also a {appliance} at home, and it runs fine."),
            V("इसलिए बिजली की दिक़्क़त नहीं है।",
              "Isliye bijli ki diqqat nahin hai.",
              "So it is not a power problem."),
        ),
        L(
            V("न दरवाज़ा खुला छोड़ा, न ज़्यादा सामान भरा।",
              "Na darwaaza khula chhoda, na zyaada saamaan bhara.",
              "We neither left the door open nor overfilled it."),
            V("{gas} का काम वारंटी में होना चाहिए था।",
              "{gas} ka kaam warranty mein hona chaahiye tha.",
              "The {gas} work should have been under warranty."),
        ),
        OPT(
            V("आदमी ने तीन महीने की गारंटी कही थी।",
              "Aadmi ne teen maheene ki guarantee kahi thi.",
              "The man had said there was a three-month guarantee."),
            V("वह काग़ज़ पर नहीं लिखा था।",
              "Wah kaagaz par nahin likha tha.",
              "That was not written on paper."),
        ),
        OPT(
            V("अगर कंप्रेसर ख़राब है, तो साफ़ बता दीजिए।",
              "Agar compressor kharaab hai, to saaf bata dijiye.",
              "If the compressor is bad, say so plainly."),
            V("मैं नया ले लेने के बारे में सोच {g_lunga}।",
              "Main naya le lene ke baare mein soch {g_lunga}.",
              "I will think about buying a new one."),
        ),
        OPT(
            V("घर में छोटे बच्चे हैं, दूध रोज़ चाहिए।",
              "Ghar mein chhote bachche hain, doodh roz chaahiye.",
              "There are small children at home and milk is needed daily."),
            V("इसलिए जल्दी देखना ज़रूरी है।",
              "Isliye jaldi dekhna zaroori hai.",
              "That is why looking at it quickly matters."),
        ),
        L(
            V("अगर {days} दिन में आदमी नहीं आया, तो मैं बाहर से करवा {g_lunga}।",
              "Agar {days} din mein aadmi nahin aaya, to main baahar se karvaa {g_lunga}.",
              "If the man does not come within {days} days, I will get it done outside."),
            V("अगर {gas} का काम मुफ़्त में हो जाए, तो मुझे कोई शिकायत नहीं।",
              "Agar {gas} ka kaam muft mein ho jaaye, to mujhe koi shikaayat nahin.",
              "If the {gas} work is redone free, I have no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {d2} को आदमी आ सकता है या नहीं।",
              "Kripya {phone} par bata dijiye ki {d2} ko aadmi aa sakta hai ya nahin.",
              "Please tell me on {phone} whether the man can come on {d2}."),
            V("{ref} पर क्या तय हुआ, {phone} पर भेज दीजिए।",
              "{ref} par kya tay hua, {phone} par bhej dijiye.",
              "Send to {phone} what was decided on {ref}."),
        ),
    ])


def b_micro(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, city=S.pick(rng, E.CITY), company=S.pick(rng, E.COMPANY),
        shop=S.pick(rng, E.SHOP),
        cost=rupees(rng.choice([1600, 2300, 3100])),
        price=rupees(rng.choice([7500, 9800, 12500])),
        ref=S.numeric_code(rng, 8, [4, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        weeks=small(rng.choice([2, 3, 4])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_micro = Scenario(
    "microwave_repair", "A microwave kept at a service centre for weeks",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_micro,
    [
        L(
            V("{greet}, {name} {g_bol}, माइक्रोवेव अब तक ठीक होकर नहीं आया।",
              "{greet}, {name} {g_bol}, microwave ab tak theek hokar nahin aaya.",
              "{greet}, this is {name}; the microwave has still not come back repaired."),
            V("{greet}, मैं {name} {g_bol} {city} से, पर्ची {ref} मेरी है।",
              "{greet}, main {name} {g_bol} {city} se, parchi {ref} meri hai.",
              "{greet}, this is {name} from {city}; slip {ref} is mine."),
            V("{d1} को {shop} पर जमा किया था।",
              "{d1} ko {shop} par jama kiya tha.",
              "I handed it in at {shop} on {d1}."),
            V("{name} {g_bol}, {weeks} हफ़्ते हो गए, कोई ख़बर नहीं।",
              "{name} {g_bol}, {weeks} hafte ho gaye, koi khabar nahin.",
              "This is {name}; {weeks} weeks have passed with no news."),
        ),
        L(
            V("पर्ची संख्या {ref} है और माइक्रोवेव {company} का है।",
              "Parchi sankhya {ref} hai aur microwave {company} ka hai.",
              "The slip number is {ref} and the microwave is a {company} one."),
            V("{shop} पर ही जमा हुआ था, रसीद मेरे पास है।",
              "{shop} par hi jama hua tha, raseed mere paas hai.",
              "It was handed in at {shop} itself, and I have the receipt."),
        ),
        L(
            V("मरम्मत का {cost} बताया गया था।",
              "Marammat ka {cost} bataaya gaya tha.",
              "{cost} was quoted for the repair."),
            V("नया लेने पर {price} लगेगा, इसलिए ठीक करवाना चुना था।",
              "Naya lene par {price} lagega, isliye theek karvaana chuna tha.",
              "A new one costs {price}, so I chose to get it repaired."),
        ),
        OPT(
            V("फ़ोन करने पर हर बार नया वादा मिलता है।",
              "Phone karne par har baar naya waada milta hai.",
              "Every time I ring, I get a new promise."),
            V("पुरज़ा आने वाला है, यही जवाब रहता है।",
              "Purza aane waala hai, yahi jawaab rehta hai.",
              "The part is on its way, that is always the answer."),
        ),
        L(
            V("न मैंने ख़ुद खोला, न किसी और से खुलवाया।",
              "Na maine khud khola, na kisi aur se khulvaaya.",
              "I neither opened it myself nor had anyone else open it."),
            V("{ref} पर सब काग़ज़ दर्ज हैं।",
              "{ref} par sab kaagaz darj hain.",
              "All the papers are recorded on {ref}."),
        ),
        OPT(
            V("घर में रोज़ का खाना गरम करने का यही सहारा था।",
              "Ghar mein roz ka khaana garam karne ka yahi sahaara tha.",
              "This was the only way we warmed the daily food at home."),
            V("अब गैस पर करना पड़ता है।",
              "Ab gas par karna padta hai.",
              "Now it has to be done on the gas."),
        ),
        OPT(
            V("अगर पुरज़ा मिल ही नहीं रहा, तो साफ़ बता दीजिए।",
              "Agar purza mil hi nahin raha, to saaf bata dijiye.",
              "If the part is simply not available, say so plainly."),
            V("मैं अपना सामान वापस ले आ {g_jaunga}।",
              "Main apna saamaan waapas le aa {g_jaunga}.",
              "I will take my own thing back."),
        ),
        OPT(
            V("{cost} में अगर ठीक नहीं होता, तो मैं पहले ही मना कर देता।",
              "{cost} mein agar theek nahin hota, to main pehle hi mana kar deta.",
              "If it could not be fixed for {cost}, I would have refused at the start."),
            V("इतनी देर का कोई मतलब नहीं है।",
              "Itni der ka koi matlab nahin hai.",
              "There is no sense in this much delay."),
        ),
        L(
            V("अगर {days} दिन में काम नहीं हुआ, तो मुझे शिकायत दर्ज करानी पड़ेगी।",
              "Agar {days} din mein kaam nahin hua, to mujhe shikaayat darj karaani padegi.",
              "If the work is not done within {days} days, I will have to register a complaint."),
            V("अगर {d2} तक तैयार हो जाए, तो मैं ख़ुद ले आ {g_jaunga}।",
              "Agar {d2} tak taiyaar ho jaaye, to main khud le aa {g_jaunga}.",
              "If it is ready by {d2}, I will come and collect it myself."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या हुआ।",
              "Kripya {phone} par bata dijiye ki {ref} par kya hua.",
              "Please tell me on {phone} what has happened with {ref}."),
            V("तैयार होते ही {phone} पर ख़बर कर दीजिए।",
              "Taiyaar hote hi {phone} par khabar kar dijiye.",
              "As soon as it is ready, let me know on {phone}."),
        ),
    ])


def b_chimney(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, city=S.pick(rng, E.CITY), company=S.pick(rng, E.COMPANY),
        locality=S.pick(rng, E.LOCALITY),
        amc=rupees(rng.choice([2400, 3600, 4500])),
        visit=rupees(rng.choice([500, 650, 800])),
        ref=S.numeric_code(rng, 7, [3, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        cleans=small(rng.choice([2, 3, 4])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_chimney = Scenario(
    "chimney_amc", "A kitchen chimney service contract not honoured",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_chimney,
    [
        L(
            V("{greet}, {name} {g_bol}, चिमनी की सफ़ाई का करार पूरा नहीं हुआ।",
              "{greet}, {name} {g_bol}, chimney ki safaai ka karaar poora nahin hua.",
              "{greet}, this is {name}; the chimney cleaning contract has not been honoured."),
            V("{greet}, मैं {name} {g_bol} {city} से, करार {ref} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, karaar {ref} mera hai.",
              "{greet}, this is {name} from {city}; contract {ref} is mine."),
            V("{d1} को {amc} देकर सालाना करार लिया था।",
              "{d1} ko {amc} dekar saalaana karaar liya tha.",
              "On {d1} I paid {amc} and took the annual contract."),
            V("{name} {g_bol}, साल में {cleans} सफ़ाई होनी थी, एक भी नहीं हुई।",
              "{name} {g_bol}, saal mein {cleans} safaai honi thi, ek bhi nahin hui.",
              "This is {name}; {cleans} cleanings were due in the year and not one happened."),
        ),
        L(
            V("करार संख्या {ref} है और चिमनी {company} की है।",
              "Karaar sankhya {ref} hai aur chimney {company} ki hai.",
              "The contract number is {ref} and the chimney is from {company}."),
            V("घर {locality} में है, रसोई ऊपर की मंज़िल पर है।",
              "Ghar {locality} mein hai, rasoi oopar ki manzil par hai.",
              "The house is in {locality} and the kitchen is on the upper floor."),
        ),
        L(
            V("करार में {cleans} सफ़ाई और पुरज़े मुफ़्त लिखा था।",
              "Karaar mein {cleans} safaai aur purze muft likha tha.",
              "The contract said {cleans} cleanings and free parts."),
            V("अब आने वाला {visit} अलग से माँगता है।",
              "Ab aane waala {visit} alag se maangta hai.",
              "Now the man who comes asks for {visit} separately."),
        ),
        OPT(
            V("जाली पर इतना तेल जम गया है कि हवा नहीं खींचती।",
              "Jaali par itna tel jam gaya hai ki hawa nahin kheenchti.",
              "So much oil has caked on the mesh that it does not pull air."),
            V("रसोई में धुआँ भर जाता है।",
              "Rasoi mein dhuaan bhar jaata hai.",
              "The kitchen fills with smoke."),
        ),
        L(
            V("न मैंने करार तोड़ा, न कोई किस्त रोकी।",
              "Na maine karaar toda, na koi kist roki.",
              "I did not break the contract, nor hold back any instalment."),
            V("{amc} पूरा एक साथ दिया था।",
              "{amc} poora ek saath diya tha.",
              "I paid the whole {amc} in one go."),
        ),
        OPT(
            V("दो बार तारीख़ तय हुई, दोनों बार कोई नहीं आया।",
              "Do baar taareekh tay hui, donon baar koi nahin aaya.",
              "A date was fixed twice, and nobody came either time."),
            V("मैं दोनों दिन छुट्टी लेकर घर पर था।",
              "Main donon din chhutti lekar ghar par tha.",
              "I took leave and stayed home on both days."),
        ),
        OPT(
            V("अगर करार में {visit} लगता है, तो काग़ज़ पर दिखा दीजिए।",
              "Agar karaar mein {visit} lagta hai, to kaagaz par dikha dijiye.",
              "If {visit} applies under the contract, show it on paper."),
            V("दिख जाए तो मैं दे {g_dunga}।",
              "Dikh jaaye to main de {g_dunga}.",
              "If it is shown, I will pay it."),
        ),
        OPT(
            V("घर में त्योहार पर खाना बहुत बनता है।",
              "Ghar mein tyohaar par khaana bahut banta hai.",
              "A lot of cooking happens at home during the festival."),
            V("उससे पहले सफ़ाई हो जाए, तो अच्छा रहेगा।",
              "Usse pehle safaai ho jaaye, to achchha rahega.",
              "It will be good if the cleaning happens before that."),
        ),
        L(
            V("अगर {days} दिन में सफ़ाई नहीं हुई, तो मैं {amc} वापस माँग {g_lunga}।",
              "Agar {days} din mein safaai nahin hui, to main {amc} waapas maang {g_lunga}.",
              "If the cleaning does not happen within {days} days, I will ask for {amc} back."),
            V("अगर {d2} को आदमी आ जाए, तो मैं घर पर रह {g_jaunga}।",
              "Agar {d2} ko aadmi aa jaaye, to main ghar par reh {g_jaunga}.",
              "If the man comes on {d2}, I will stay at home."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} में क्या-क्या शामिल है।",
              "Kripya {phone} par bata dijiye ki {ref} mein kya-kya shaamil hai.",
              "Please tell me on {phone} what all is included in {ref}."),
            V("तारीख़ तय हो जाए तो {phone} पर भेज दीजिए।",
              "Taareekh tay ho jaaye to {phone} par bhej dijiye.",
              "Once a date is fixed, send it to {phone}."),
        ),
    ])


SCENARIOS = [sc_washing, sc_fridge, sc_micro, sc_chimney]
