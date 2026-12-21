# Food: table bookings, tiffin service, a bakery order, a canteen contract.
#
# Three of these are orders being placed rather than complaints, which is where
# the corpus is thinnest -- a speaker counting plates, fixing a time and agreeing
# a rate sounds nothing like a speaker who has been wronged.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, rupees, small


def b_table(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 20)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY), dish=S.pick(rng, E.DISH),
        people=small(rng.choice([6, 8, 10, 12, 14])),
        rate=rupees(rng.choice([350, 450, 600, 800])),
        advance=rupees(rng.choice([1000, 2000, 3000])),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([7, 8, 9]), rng.choice([0, 30]), "raat"),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        relation=S.pick(rng, E.RELATION_F), **g)


sc_table = Scenario(
    "table_booking", "Booking a table for a family dinner",
    ["places", "times", "amounts", "numbers", "negation", "condition"],
    b_table,
    [
        L(
            V("{greet}, {name} {g_bol}, {d1} की शाम के लिए टेबल बुक करनी है।",
              "{greet}, {name} {g_bol}, {d1} ki shaam ke liye table book karni hai.",
              "{greet}, this is {name}; I need to book a table for the evening of {d1}."),
            V("{greet}, मैं {name} {g_bol} {locality} से, {people} लोगों की जगह चाहिए।",
              "{greet}, main {name} {g_bol} {locality} se, {people} logon ki jagah chaahiye.",
              "{greet}, this is {name} from {locality}; I need room for {people} people."),
            V("{d1} को {time} पर {people} लोग आ रहे हैं, जगह मिल जाएगी?",
              "{d1} ko {time} par {people} log aa rahe hain, jagah mil jaayegi?",
              "{people} people are coming at {time} on {d1}; will there be room?"),
            V("{name} {g_bol}, पिछली बार भी {shop} में ही बुक करवाया {g_tha}।",
              "{name} {g_bol}, pichhli baar bhi {shop} mein hi book karvaaya {g_tha}.",
              "This is {name}; last time too I booked at {shop}."),
        ),
        L(
            V("{d1} को {time} के लिए {people} लोगों की टेबल चाहिए।",
              "{d1} ko {time} ke liye {people} logon ki table chaahiye.",
              "I need a table for {people} people at {time} on {d1}."),
            V("{shop} में {time} तक सब पहुँच जाएँगे, देर नहीं होगी।",
              "{shop} mein {time} tak sab pahunch jaayenge, der nahin hogi.",
              "Everyone will reach {shop} by {time}; there will be no delay."),
        ),
        L(
            V("खाने में {dish} ज़रूर रखिएगा, घर में सबको वही पसंद है।",
              "Khaane mein {dish} zaroor rakhiyega, ghar mein sabko wahi pasand hai.",
              "Do keep {dish} on the menu; everyone at home likes it."),
            V("{rate} प्रति व्यक्ति की थाली है, यह आपके यहाँ से पता चला।",
              "{rate} prati vyakti ki thaali hai, yah aapke yahaan se pata chala.",
              "The set meal is {rate} a head, as I learned from your side."),
        ),
        OPT(
            V("मेरी {relation} का जन्मदिन है, इसलिए थोड़ा ख़ास रखना {g_chahta}।",
              "Meri {relation} ka janmdin hai, isliye thoda khaas rakhna {g_chahta}.",
              "It is my {relation}'s birthday, so I want to make it a little special."),
            V("एक केक भी चाहिए, जो {time} के बाद लाया जाए।",
              "Ek cake bhi chaahiye, jo {time} ke baad laaya jaaye.",
              "I also want a cake, to be brought after {time}."),
        ),
        L(
            V("{people} से ज़्यादा लोग नहीं होंगे, इसका भरोसा दे {g_sakta}।",
              "{people} se zyaada log nahin honge, iska bharosa de {g_sakta}.",
              "There will not be more than {people} people; I can promise that."),
            V("न किसी को नॉनवेज चाहिए, न कोई तीखा खाना खाता है।",
              "Na kisi ko nonveg chaahiye, na koi teekha khaana khaata hai.",
              "Nobody wants non-vegetarian, and nobody eats spicy food."),
        ),
        OPT(
            V("{advance} अभी भेज {g_dunga}, बाक़ी वहीं दे {g_dunga}।",
              "{advance} abhi bhej {g_dunga}, baaki wahin de {g_dunga}.",
              "I will send {advance} now and pay the rest there."),
            V("{shop} में पार्किंग की जगह है या बाहर खड़ी करनी होगी?",
              "{shop} mein parking ki jagah hai ya baahar khadi karni hogi?",
              "Is there parking at {shop}, or will we have to park outside?"),
        ),
        OPT(
            V("बच्चों के लिए एक अलग मेज़ लगा दीजिए तो अच्छा रहेगा।",
              "Bachchon ke liye ek alag mez laga dijiye to achchha rahega.",
              "It would be good if you could set a separate table for the children."),
            V("{locality} से आने में आधा घंटा लगता है, इसलिए समय पक्का चाहिए।",
              "{locality} se aane mein aadha ghanta lagta hai, isliye samay pakka chaahiye.",
              "It takes half an hour to come from {locality}, so I need the time confirmed."),
        ),
        OPT(
            V("अगर {d1} को जगह न हो तो {d2} का देख लीजिए।",
              "Agar {d1} ko jagah na ho to {d2} ka dekh lijiye.",
              "If there is no room on {d1}, please look at {d2}."),
            V("{city} में इस समय शादियाँ चल रही हैं, इसलिए पहले से पूछ {g_raha} हूँ।",
              "{city} mein is samay shaadiyaan chal rahi hain, isliye pehle se poochh {g_raha} hoon.",
              "There are weddings on in {city} just now, so I am asking in advance."),
        ),
        L(
            V("अगर {time} की जगह नहीं है, तो उससे पहले का कोई समय दे दीजिए।",
              "Agar {time} ki jagah nahin hai, to usse pehle ka koi samay de dijiye.",
              "If there is no room at {time}, please give me any time before that."),
            V("अगर {rate} में {dish} शामिल है, तो मैं आज ही पक्का कर {g_dunga}।",
              "Agar {rate} mein {dish} shaamil hai, to main aaj hi pakka kar {g_dunga}.",
              "If {dish} is included in {rate}, I will confirm today itself."),
        ),
        L(
            V("कृपया {phone} पर बुकिंग नंबर {ref} भिजवा दीजिए।",
              "Kripya {phone} par booking number {ref} bhijva dijiye.",
              "Please have the booking number {ref} sent to {phone}."),
            V("पक्का होते ही {phone} पर एक मैसेज कर दीजिए।",
              "Pakka hote hi {phone} par ek message kar dijiye.",
              "Once it is confirmed, please send a message to {phone}."),
        ),
    ])


def b_tiffin(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), locality=S.pick(rng, E.LOCALITY),
        apartment=S.pick(rng, E.APARTMENT), dish=S.pick(rng, E.DISH),
        monthly=rupees(rng.choice([2400, 3000, 3600, 4200])),
        daily=rupees(rng.choice([80, 100, 120])),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([12, 1, 2]), rng.choice([0, 15, 30]), "dopahar"),
        days=small(rng.choice([5, 7, 10])),
        late=small(rng.choice([30, 40, 45])),
        company=S.pick(rng, E.COMPANY), **g)


sc_tiffin = Scenario(
    "tiffin_service", "A lunch service arriving late and short",
    ["times", "amounts", "places", "numbers", "negation", "condition"],
    b_tiffin,
    [
        L(
            V("{greet}, {name} {g_bol}, टिफ़िन को लेकर एक बात कहनी है।",
              "{greet}, {name} {g_bol}, tiffin ko lekar ek baat kehni hai.",
              "{greet}, this is {name}; I have something to say about the tiffin."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, खाना रोज़ देर से आ रहा है।",
              "{greet}, main {name} {g_bol} {apartment} se, khaana roz der se aa raha hai.",
              "{greet}, this is {name} from {apartment}; the food comes late every day."),
            V("{d1} से टिफ़िन {late} मिनट देर से पहुँच रहा है।",
              "{d1} se tiffin {late} minute der se pahunch raha hai.",
              "Since {d1} the tiffin has been arriving {late} minutes late."),
            V("{name} {g_bol}, महीने के {monthly} देने के बाद भी यही हाल है।",
              "{name} {g_bol}, maheene ke {monthly} dene ke baad bhi yahi haal hai.",
              "This is {name}; even after paying {monthly} a month it is like this."),
        ),
        L(
            V("महीने का {monthly} दे {g_chuka} हूँ, यानी एक दिन का {daily}।",
              "Maheene ka {monthly} de {g_chuka} hoon, yaani ek din ka {daily}.",
              "I have paid {monthly} for the month, which works out to {daily} a day."),
            V("{shop} से {d1} को ही पूरा पैसा ले लिया गया था।",
              "{shop} se {d1} ko hi poora paisa le liya gaya tha.",
              "{shop} took the whole amount on {d1} itself."),
        ),
        L(
            V("खाना {time} तक आना चाहिए, पर {late} मिनट बाद आता है।",
              "Khaana {time} tak aana chaahiye, par {late} minute baad aata hai.",
              "The food should come by {time}, but it arrives {late} minutes later."),
            V("{dish} तो कई दिन से आया ही नहीं, हर बार वही सब्ज़ी है।",
              "{dish} to kai din se aaya hi nahin, har baar wahi sabzi hai.",
              "{dish} has not come for several days; it is the same vegetable every time."),
        ),
        OPT(
            V("{company} में खाने का समय तय है, उसके बाद मौक़ा नहीं मिलता।",
              "{company} mein khaane ka samay tay hai, uske baad mauka nahin milta.",
              "The lunch break at {company} is fixed, and after it there is no chance."),
            V("{time} के बाद खाना ठंडा हो चुका होता है।",
              "{time} ke baad khaana thanda ho chuka hota hai.",
              "By the time it comes after {time}, the food has gone cold."),
        ),
        L(
            V("मैंने कभी देर से पैसा नहीं दिया, न कोई शिकायत पहले की।",
              "Maine kabhi der se paisa nahin diya, na koi shikaayat pehle ki.",
              "I have never paid late, and I have not complained before."),
            V("{apartment} का पता साफ़ बताया था, रास्ता मुश्किल नहीं है।",
              "{apartment} ka pata saaf bataaya tha, raasta mushkil nahin hai.",
              "I gave the address of {apartment} clearly, and the way is not difficult."),
        ),
        OPT(
            V("{locality} के और लोग भी यही कह रहे हैं।",
              "{locality} ke aur log bhi yahi keh rahe hain.",
              "Others in {locality} are saying the same thing."),
            V("पहले खाना {time} से पहले ही आ जाता था।",
              "Pehle khaana {time} se pehle hi aa jaata tha.",
              "Earlier the food used to come before {time}."),
        ),
        OPT(
            V("रोटियाँ भी कम आती हैं, {daily} के हिसाब से यह ठीक नहीं।",
              "Rotiyaan bhi kam aati hain, {daily} ke hisaab se yah theek nahin.",
              "Fewer rotis come as well, which is not right for {daily} a day."),
            V("दाल में पानी ज़्यादा होता है, यह मैं रोज़ देख {g_raha} हूँ।",
              "Daal mein paani zyaada hota hai, yah main roz dekh {g_raha} hoon.",
              "There is too much water in the dal, and I see it every day."),
        ),
        OPT(
            V("{shop} से बात करने की कोशिश की, कोई फ़ोन नहीं उठाता।",
              "{shop} se baat karne ki koshish ki, koi phone nahin uthaata.",
              "I tried to speak to {shop}, but nobody picks up the phone."),
            V("{d2} को भी यही हुआ, खाना {late} मिनट देर से आया।",
              "{d2} ko bhi yahi hua, khaana {late} minute der se aaya.",
              "The same thing happened on {d2}; the food came {late} minutes late."),
        ),
        L(
            V("अगर {days} दिन में समय ठीक नहीं हुआ, तो मैं टिफ़िन बंद करवा {g_dunga}।",
              "Agar {days} din mein samay theek nahin hua, to main tiffin band karva {g_dunga}.",
              "If the timing is not fixed within {days} days, I will have the tiffin stopped."),
            V("अगर {time} तक खाना आ जाए, तो मुझे कोई शिकायत नहीं रहेगी।",
              "Agar {time} tak khaana aa jaaye, to mujhe koi shikaayat nahin rahegi.",
              "If the food comes by {time}, I will have no complaint left."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि कल से समय क्या रहेगा।",
              "Kripya {phone} par bata dijiye ki kal se samay kya rahega.",
              "Please tell me on {phone} what the timing will be from tomorrow."),
            V("कुछ तय हो जाए तो {phone} पर ख़बर कर दीजिए।",
              "Kuch tay ho jaaye to {phone} par khabar kar dijiye.",
              "Once something is settled, let me know on {phone}."),
        ),
    ])


def b_bakery(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 15)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), sweet=S.pick(rng, E.SWEET),
        locality=S.pick(rng, E.LOCALITY), city=S.pick(rng, E.CITY),
        kilos=small(rng.choice([3, 5, 8, 10])),
        rate=rupees(rng.choice([420, 520, 640, 760])),
        total=rupees(rng.choice([2400, 3600, 5200])),
        advance=rupees(rng.choice([500, 1000, 1500])),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([9, 10, 11]), rng.choice([0, 30]), "subah"),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        relation=S.pick(rng, E.RELATION_M), **g)


sc_bakery = Scenario(
    "sweets_booking", "Ordering sweets for a function, by weight",
    ["amounts", "numbers", "times", "products", "negation", "condition"],
    b_bakery,
    [
        L(
            V("{greet}, {name} {g_bol}, {d1} के लिए मिठाई का ऑर्डर देना है।",
              "{greet}, {name} {g_bol}, {d1} ke liye mithaai ka order dena hai.",
              "{greet}, this is {name}; I need to place an order for sweets for {d1}."),
            V("{greet}, मैं {name} {g_bol} {locality} से, {kilos} किलो चाहिए।",
              "{greet}, main {name} {g_bol} {locality} se, {kilos} kilo chaahiye.",
              "{greet}, this is {name} from {locality}; I need {kilos} kilos."),
            V("{d1} को घर में कार्यक्रम है, {sweet} चाहिए होगी।",
              "{d1} ko ghar mein kaaryakram hai, {sweet} chaahiye hogi.",
              "There is a function at home on {d1}, and {sweet} will be needed."),
            V("{name} {g_bol}, पिछली बार {shop} से ही लिया {g_tha}।",
              "{name} {g_bol}, pichhli baar {shop} se hi liya {g_tha}.",
              "This is {name}; last time too I took it from {shop}."),
        ),
        L(
            V("{kilos} किलो {sweet} चाहिए, {d1} की सुबह तक।",
              "{kilos} kilo {sweet} chaahiye, {d1} ki subah tak.",
              "I need {kilos} kilos of {sweet} by the morning of {d1}."),
            V("भाव {rate} प्रति किलो बताया गया था, वही रहेगा न?",
              "Bhaav {rate} prati kilo bataaya gaya tha, wahi rahega na?",
              "The rate quoted was {rate} a kilo; will that hold?"),
        ),
        L(
            V("{rate} के हिसाब से कुल {total} बनते हैं, यही सही है?",
              "{rate} ke hisaab se kul {total} bante hain, yahi sahi hai?",
              "At {rate} the total comes to {total}; is that right?"),
            V("{advance} अभी दे {g_dunga}, बाक़ी {d1} को उठाते समय।",
              "{advance} abhi de {g_dunga}, baaki {d1} ko uthaate samay.",
              "I will pay {advance} now and the rest when I collect on {d1}."),
        ),
        OPT(
            V("मेरे {relation} के घर से भी लोग आ रहे हैं, इसलिए मात्रा ज़्यादा है।",
              "Mere {relation} ke ghar se bhi log aa rahe hain, isliye maatra zyaada hai.",
              "People are coming from my {relation}'s house too, which is why the quantity is large."),
            V("{city} से बाहर भी कुछ डिब्बे भेजने हैं।",
              "{city} se baahar bhi kuch dibbe bhejne hain.",
              "Some boxes have to be sent outside {city} as well."),
        ),
        L(
            V("{sweet} में चाँदी का वर्क़ नहीं चाहिए, घर में कुछ लोग मना करते हैं।",
              "{sweet} mein chaandi ka warq nahin chaahiye, ghar mein kuch log mana karte hain.",
              "I do not want silver leaf on the {sweet}; some people at home refuse it."),
            V("न मैदा ज़्यादा हो, न मिठास तेज़, बाक़ी आप जैसा ठीक समझें।",
              "Na maida zyaada ho, na mithaas tez, baaki aap jaisa theek samjhen.",
              "Not too much refined flour and not too sweet; for the rest, as you think best."),
        ),
        OPT(
            V("डिब्बे अलग-अलग बाँध दीजिए, {kilos} किलो एक साथ नहीं।",
              "Dibbe alag-alag baandh dijiye, {kilos} kilo ek saath nahin.",
              "Please pack them in separate boxes, not all {kilos} kilos together."),
            V("{time} तक मैं {shop} पहुँच {g_jaunga}, तैयार रखवा दीजिए।",
              "{time} tak main {shop} pahunch {g_jaunga}, taiyaar rakhva dijiye.",
              "I will reach {shop} by {time}; please have it ready."),
        ),
        OPT(
            V("अगर {sweet} ताज़ी न हो तो दूसरी बता दीजिए, मैं बदल {g_lunga}।",
              "Agar {sweet} taaza na ho to doosri bata dijiye, main badal {g_lunga}.",
              "If the {sweet} will not be fresh, suggest another and I will change it."),
            V("{d2} को भी एक छोटा ऑर्डर देना पड़ सकता है।",
              "{d2} ko bhi ek chhota order dena pad sakta hai.",
              "I may have to place a small order on {d2} as well."),
        ),
        OPT(
            V("रसीद ज़रूर दीजिए, {total} का हिसाब घर में देना होता है।",
              "Raseed zaroor dijiye, {total} ka hisaab ghar mein dena hota hai.",
              "Do give a receipt; the account for {total} has to be shown at home."),
            V("{locality} तक पहुँचाने की सुविधा हो तो और अच्छा।",
              "{locality} tak pahunchaane ki suvidha ho to aur achchha.",
              "If you can deliver to {locality}, that would be even better."),
        ),
        L(
            V("अगर {rate} से भाव बढ़ा, तो मुझे पहले बता दीजिए।",
              "Agar {rate} se bhaav badha, to mujhe pehle bata dijiye.",
              "If the rate goes above {rate}, please tell me beforehand."),
            V("अगर {d1} की सुबह तक तैयार न हो, तो अभी बता दीजिए।",
              "Agar {d1} ki subah tak taiyaar na ho, to abhi bata dijiye.",
              "If it will not be ready by the morning of {d1}, tell me now."),
        ),
        L(
            V("कृपया {phone} पर ऑर्डर नंबर {ref} भिजवा दीजिए।",
              "Kripya {phone} par order number {ref} bhijva dijiye.",
              "Please have the order number {ref} sent to {phone}."),
            V("तैयार होते ही {phone} पर ख़बर कर दीजिए, मैं ले {g_jaunga}।",
              "Taiyaar hote hi {phone} par khabar kar dijiye, main le {g_jaunga}.",
              "As soon as it is ready, let me know on {phone} and I will collect it."),
        ),
    ])


def b_canteen(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 45)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), city=S.pick(rng, E.CITY),
        shop=S.pick(rng, E.SHOP), dish=S.pick(rng, E.DISH),
        staff=small(rng.choice([40, 60, 85, 120])),
        rate=rupees(rng.choice([55, 70, 85, 100])),
        monthly=rupees(rng.choice([120000, 180000, 250000])),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([12, 1]), rng.choice([0, 30]), "dopahar"),
        months=small(rng.choice([6, 12, 18, 24])),
        ref=S.alpha_code(rng, 2, 6, [2, 3, 3], style=st),
        days=small(rng.choice([7, 10, 15])), **g)


sc_canteen = Scenario(
    "canteen_contract", "Quoting for a factory canteen contract",
    ["organisations", "amounts", "numbers", "times", "negation", "condition"],
    b_canteen,
    [
        L(
            V("{greet}, {name} {g_bol}, कैंटीन के ठेके के बारे में बात करनी है।",
              "{greet}, {name} {g_bol}, canteen ke theke ke baare mein baat karni hai.",
              "{greet}, this is {name}; I want to talk about the canteen contract."),
            V("{greet}, मैं {name} {g_bol} {shop} से, {company} के लिए भाव देना है।",
              "{greet}, main {name} {g_bol} {shop} se, {company} ke liye bhaav dena hai.",
              "{greet}, this is {name} from {shop}; I want to quote for {company}."),
            V("आपके यहाँ {staff} लोगों का खाना बनता है, यही सुना है।",
              "Aapke yahaan {staff} logon ka khaana banta hai, yahi suna hai.",
              "I hear food is made for {staff} people at your place."),
            V("{name} {g_bol}, {ref} वाली निविदा में हमने भी भाव भरा {g_tha}।",
              "{name} {g_bol}, {ref} waali nivida mein humne bhi bhaav bhara {g_tha}.",
              "This is {name}; we also quoted in the tender {ref}."),
        ),
        L(
            V("निविदा संख्या {ref} है और उसमें {staff} लोगों का ज़िक्र है।",
              "Nivida sankhya {ref} hai aur usmein {staff} logon ka zikr hai.",
              "The tender number is {ref} and it mentions {staff} people."),
            V("{ref} के हिसाब से हमने {rate} प्रति थाली का भाव दिया था।",
              "{ref} ke hisaab se humne {rate} prati thaali ka bhaav diya tha.",
              "Against {ref} we quoted a rate of {rate} a plate."),
        ),
        L(
            V("{rate} में दाल, सब्ज़ी, रोटी और चावल सब शामिल रहेगा।",
              "{rate} mein daal, sabzi, roti aur chaawal sab shaamil rahega.",
              "At {rate} the dal, vegetable, roti and rice will all be included."),
            V("हफ़्ते में दो दिन {dish} भी दे {g_dunga}, उसी भाव में।",
              "Hafte mein do din {dish} bhi de {g_dunga}, usi bhaav mein.",
              "Twice a week I will give {dish} as well, at the same rate."),
        ),
        OPT(
            V("महीने का हिसाब क़रीब {monthly} बैठेगा, {staff} लोगों पर।",
              "Maheene ka hisaab kareeb {monthly} baithega, {staff} logon par.",
              "The monthly figure will come to about {monthly} for {staff} people."),
            V("{months} महीने का ठेका हो तो भाव और कम कर {g_sakta}।",
              "{months} mahine ka theka ho to bhaav aur kam kar {g_sakta}.",
              "If the contract is for {months} months, I can bring the rate down further."),
        ),
        L(
            V("{time} तक खाना तैयार मिलेगा, इसमें कभी देर नहीं होगी।",
              "{time} tak khaana taiyaar milega, ismein kabhi der nahin hogi.",
              "The food will be ready by {time}, and there will never be a delay in this."),
            V("न बासी सामान लगेगा, न {rate} से ऊपर कुछ माँगा जाएगा।",
              "Na baasi saamaan lagega, na {rate} se oopar kuch maanga jaayega.",
              "No stale material will be used, and nothing above {rate} will be asked for."),
        ),
        OPT(
            V("{shop} {months} महीने से {city} में यही काम कर रहा है।",
              "{shop} {months} mahine se {city} mein yahi kaam kar raha hai.",
              "{shop} has been doing this work in {city} for {months} months."),
            V("हमारे पास अपने बर्तन और अपना स्टाफ़ दोनों हैं।",
              "Hamaare paas apne bartan aur apna staff donon hain.",
              "We have both our own utensils and our own staff."),
        ),
        OPT(
            V("{company} चाहे तो एक दिन का खाना बनाकर दिखा {g_sakta}।",
              "{company} chaahe to ek din ka khaana banaakar dikha {g_sakta}.",
              "If {company} wishes, I can cook one day's food as a trial."),
            V("{d2} को आकर रसोई भी देख {g_sakta}।",
              "{d2} ko aakar rasoi bhi dekh {g_sakta}.",
              "I can come on {d2} and look at the kitchen as well."),
        ),
        OPT(
            V("भुगतान महीने के आख़िर में हो जाए तो ठीक रहेगा।",
              "Bhugtaan maheene ke aakhir mein ho jaaye to theek rahega.",
              "It would suit us if payment came at the end of the month."),
            V("{staff} की गिनती बढ़े तो भाव वही रहेगा, बदलेगा नहीं।",
              "{staff} ki ginti badhe to bhaav wahi rahega, badlega nahin.",
              "If the count of {staff} goes up, the rate will stay the same and not change."),
        ),
        L(
            V("अगर {d1} तक फ़ैसला हो जाए, तो हम तैयारी शुरू कर देंगे।",
              "Agar {d1} tak faisla ho jaaye, to hum taiyaari shuru kar denge.",
              "If a decision comes by {d1}, we will start preparing."),
            V("अगर {rate} ज़्यादा लगे, तो एक बार बैठकर बात कर लेते हैं।",
              "Agar {rate} zyaada lage, to ek baar baithkar baat kar lete hain.",
              "If {rate} seems high, let us sit down and talk it over once."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki {ref} par kya tay hua.",
              "Please tell me on {phone} what has been decided on {ref}."),
            V("फ़ैसला होते ही {phone} पर ख़बर कर दीजिए।",
              "Faisla hote hi {phone} par khabar kar dijiye.",
              "As soon as a decision is made, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_table, sc_tiffin, sc_bakery, sc_canteen]
