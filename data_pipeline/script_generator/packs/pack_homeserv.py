# Tradesmen and household services: pest control, painting, carpentry, salons.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, rupees, small


def b_pest(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 25)
    return dict(
        name=name, apartment=S.pick(rng, E.APARTMENT), company=S.pick(rng, E.COMPANY),
        locality=S.pick(rng, E.LOCALITY),
        charge=rupees(rng.choice([1800, 2500, 3200, 4000])),
        rooms=small(rng.choice([2, 3, 4])),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([9, 10, 11]), rng.choice([0, 30]), "subah"),
        months=small(rng.choice([3, 6, 12])),
        weeks=small(rng.randrange(2, 8)),
        days=small(rng.choice([3, 5, 7])),
        ref=S.numeric_code(rng, 7, [3, 4], style=st),
        relation=S.pick(rng, E.RELATION_F), **g)


sc_pest = Scenario(
    "pest_control", "A pest treatment that has not held for its guarantee",
    ["amounts", "times", "numbers", "digits", "negation", "condition"],
    b_pest,
    [
        L(
            V("{greet}, {name} {g_bol}, पेस्ट कंट्रोल को लेकर शिकायत है।",
              "{greet}, {name} {g_bol}, pest control ko lekar shikaayat hai.",
              "{greet}, this is {name}; I have a complaint about a pest treatment."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, {d1} को काम करवाया था।",
              "{greet}, main {name} {g_bol} {apartment} se, {d1} ko kaam karvaaya tha.",
              "{greet}, this is {name} from {apartment}; I had the work done on {d1}."),
            V("काम की पर्ची {ref} है, उसी के बारे में बात करनी है।",
              "Kaam ki parchi {ref} hai, usi ke baare mein baat karni hai.",
              "The job slip is {ref}, and that is what I want to talk about."),
            V("{name} {g_bol}, {charge} देने के बाद भी कीड़े वापस आ गए।",
              "{name} {g_bol}, {charge} dene ke baad bhi keede waapas aa gaye.",
              "This is {name}; even after paying {charge} the insects have come back."),
        ),
        L(
            V("पर्ची नंबर {ref} है और {charge} पूरे दे दिए गए थे।",
              "Parchi number {ref} hai aur {charge} poore de diye gaye the.",
              "The slip number is {ref} and the full {charge} was paid."),
            V("{d1} को {rooms} कमरों में दवा डाली गई थी।",
              "{d1} ko {rooms} kamron mein dawa daali gayi thi.",
              "The treatment was applied in {rooms} rooms on {d1}."),
        ),
        L(
            V("{months} महीने की गारंटी बताई गई थी, {weeks} हफ़्ते भी नहीं चली।",
              "{months} mahine ki guarantee bataayi gayi thi, {weeks} hafte bhi nahin chali.",
              "A guarantee of {months} months was promised; it did not last even {weeks} weeks."),
            V("{weeks} हफ़्ते बाद ही रसोई में फिर वही हाल हो गया।",
              "{weeks} hafte baad hi rasoi mein phir wahi haal ho gaya.",
              "Within {weeks} weeks the kitchen was in the same state again."),
        ),
        OPT(
            V("घर में मेरी {relation} को साँस की तकलीफ़ है, दवा सोच-समझकर डलवानी है।",
              "Ghar mein meri {relation} ko saans ki takleef hai, dawa soch-samajhkar dalvaani hai.",
              "My {relation} at home has breathing trouble, so the treatment has to be done carefully."),
            V("{d2} को घर में मेहमान आ रहे हैं, उससे पहले काम होना चाहिए।",
              "{d2} ko ghar mein mehmaan aa rahe hain, usse pehle kaam hona chaahiye.",
              "Guests are coming home on {d2}, so the work should be done before that."),
        ),
        L(
            V("हमने घर में न कुछ तोड़ा, न सफ़ाई में कोई कमी रखी।",
              "Humne ghar mein na kuch toda, na safaai mein koi kami rakhi.",
              "We broke nothing in the house, and we have not been careless about cleaning."),
            V("{ref} पर जो भी कहा गया था, सब हमने माना है।",
              "{ref} par jo bhi kaha gaya tha, sab humne maana hai.",
              "Whatever was said on {ref}, we have followed all of it."),
        ),
        OPT(
            V("{company} के आदमी ने कहा था कि दोबारा मुफ़्त में आएँगे।",
              "{company} ke aadmi ne kaha tha ki dobaara muft mein aayenge.",
              "The man from {company} said they would come again free of charge."),
            V("अब फ़ोन करने पर कोई सीधा जवाब नहीं देता।",
              "Ab phone karne par koi seedha jawaab nahin deta.",
              "Now when I ring, nobody gives a straight answer."),
        ),
        OPT(
            V("{rooms} कमरों में से दो में तो दवा ठीक से डाली ही नहीं गई।",
              "{rooms} kamron mein se do mein to dawa theek se daali hi nahin gayi.",
              "In two of the {rooms} rooms the treatment was not properly applied at all."),
            V("आदमी आधे घंटे में काम निपटाकर चला गया था।",
              "Aadmi aadhe ghante mein kaam niptaakar chala gaya tha.",
              "The man finished the job in half an hour and left."),
        ),
        OPT(
            V("{charge} वापस नहीं चाहिए, बस काम ठीक से हो जाए।",
              "{charge} waapas nahin chaahiye, bas kaam theek se ho jaaye.",
              "I do not want {charge} back; I just want the work done properly."),
            V("{time} के बाद कभी भी आ जाइए, घर पर कोई न कोई रहता है।",
              "{time} ke baad kabhi bhi aa jaaiye, ghar par koi na koi rehta hai.",
              "Come any time after {time}; somebody is always at home."),
        ),
        L(
            V("अगर {days} दिन में कोई नहीं आया, तो मैं ऊपर शिकायत कर {g_dunga}।",
              "Agar {days} din mein koi nahin aaya, to main oopar shikaayat kar {g_dunga}.",
              "If nobody comes within {days} days, I will complain higher up."),
            V("अगर गारंटी {months} महीने की थी, तो दोबारा काम मुफ़्त होना चाहिए।",
              "Agar guarantee {months} mahine ki thi, to dobaara kaam muft hona chaahiye.",
              "If the guarantee was for {months} months, the repeat work should be free."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर कब आएँगे।",
              "Kripya {phone} par bata dijiye ki {ref} par kab aayenge.",
              "Please tell me on {phone} when you will come for {ref}."),
            V("आदमी भेजने से पहले {phone} पर एक कॉल कर दीजिए।",
              "Aadmi bhejne se pehle {phone} par ek call kar dijiye.",
              "Before sending a man, please give me a call on {phone}."),
        ),
    ])


def b_painter(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, apartment=S.pick(rng, E.APARTMENT), shop=S.pick(rng, E.SHOP),
        locality=S.pick(rng, E.LOCALITY),
        quote=rupees(rng.choice([28000, 42000, 56000, 75000])),
        advance=rupees(rng.choice([5000, 8000, 12000])),
        rooms=small(rng.choice([2, 3, 4, 5])),
        rate=rupees(rng.choice([18, 22, 28, 34])),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([8, 9, 10]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([7, 10, 12, 15])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st), **g)


sc_painter = Scenario(
    "painting_quote", "Settling a quote for painting a flat",
    ["amounts", "numbers", "times", "places", "negation", "condition"],
    b_painter,
    [
        L(
            V("{greet}, {name} {g_bol}, घर में पुताई करवानी है, भाव पूछना था।",
              "{greet}, {name} {g_bol}, ghar mein putaai karvaani hai, bhaav poochhna tha.",
              "{greet}, this is {name}; I want the house painted and wanted to ask the rate."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, {rooms} कमरे करवाने हैं।",
              "{greet}, main {name} {g_bol} {apartment} se, {rooms} kamre karvaane hain.",
              "{greet}, this is {name} from {apartment}; I need {rooms} rooms done."),
            V("आपके आदमी ने {d1} को आकर {quote} का अनुमान दिया था।",
              "Aapke aadmi ne {d1} ko aakar {quote} ka anumaan diya tha.",
              "Your man came on {d1} and gave an estimate of {quote}."),
            V("{name} {g_bol}, {rate} प्रति वर्ग फ़ुट का भाव बताया गया था।",
              "{name} {g_bol}, {rate} prati varg foot ka bhaav bataaya gaya tha.",
              "This is {name}; a rate of {rate} a square foot was quoted."),
        ),
        L(
            V("{rooms} कमरों का कुल {quote} बताया गया है, यही सही है?",
              "{rooms} kamron ka kul {quote} bataaya gaya hai, yahi sahi hai?",
              "The total quoted for {rooms} rooms is {quote}; is that right?"),
            V("{rate} के हिसाब से {quote} बैठता है, यह मैंने भी जोड़ा है।",
              "{rate} ke hisaab se {quote} baithta hai, yah maine bhi joda hai.",
              "At {rate} it works out to {quote}; I have added it up myself too."),
        ),
        L(
            V("{d1} से काम शुरू हो जाए तो {days} दिन में निपट जाएगा?",
              "{d1} se kaam shuru ho jaaye to {days} din mein nipat jaayega?",
              "If the work starts on {d1}, will it finish in {days} days?"),
            V("{advance} अभी दे {g_dunga}, बाक़ी काम ख़त्म होने पर।",
              "{advance} abhi de {g_dunga}, baaki kaam khatm hone par.",
              "I will give {advance} now and the rest when the work is finished."),
        ),
        OPT(
            V("रंग {shop} से ही लूँगा, वहाँ का हिसाब मेरे नाम कर दीजिएगा।",
              "Rang {shop} se hi loonga, wahaan ka hisaab mere naam kar dijiyega.",
              "I will buy the paint from {shop}; please put that account in my name."),
            V("{d2} को घर में कार्यक्रम है, उससे पहले सब साफ़ होना चाहिए।",
              "{d2} ko ghar mein kaaryakram hai, usse pehle sab saaf hona chaahiye.",
              "There is a function at home on {d2}, so everything should be clean before that."),
        ),
        L(
            V("{quote} में मज़दूरी और सामान, दोनों शामिल होने चाहिए।",
              "{quote} mein mazdoori aur saamaan, donon shaamil hone chaahiye.",
              "Both labour and material should be included in {quote}."),
            V("न बाद में कुछ और जोड़ा जाए, न {rate} से ऊपर कुछ माँगा जाए।",
              "Na baad mein kuch aur joda jaaye, na {rate} se oopar kuch maanga jaaye.",
              "Nothing should be added later, and nothing above {rate} should be asked for."),
        ),
        OPT(
            V("{time} से काम शुरू हो तो शाम तक अच्छा निपट जाता है।",
              "{time} se kaam shuru ho to shaam tak achchha nipat jaata hai.",
              "If work starts at {time}, a good amount gets done by evening."),
            V("{apartment} में लिफ़्ट है, सामान ऊपर लाने में दिक़्क़त नहीं होगी।",
              "{apartment} mein lift hai, saamaan oopar laane mein dikkat nahin hogi.",
              "There is a lift in {apartment}, so bringing material up will be no trouble."),
        ),
        OPT(
            V("पुराना रंग उतारना भी {quote} में ही गिना जाएगा न?",
              "Puraana rang utaarna bhi {quote} mein hi gina jaayega na?",
              "Scraping the old paint will also count within {quote}, will it not?"),
            V("फ़र्श और दरवाज़े ढँकना आपके आदमी ही करेंगे।",
              "Farsh aur darwaaze dhankna aapke aadmi hi karenge.",
              "Covering the floor and doors will be done by your men."),
        ),
        OPT(
            V("{locality} में आपका काम देख {g_chuka} हूँ, इसलिए पूछ {g_raha} हूँ।",
              "{locality} mein aapka kaam dekh {g_chuka} hoon, isliye poochh {g_raha} hoon.",
              "I have seen your work in {locality}, which is why I am asking."),
            V("{rooms} कमरों के अलावा रसोई भी करवा {g_sakta}।",
              "{rooms} kamron ke alaawa rasoi bhi karva {g_sakta}.",
              "Besides the {rooms} rooms, I could have the kitchen done as well."),
        ),
        L(
            V("अगर {days} दिन से ज़्यादा लगे, तो मुझे पहले बता दीजिए।",
              "Agar {days} din se zyaada lage, to mujhe pehle bata dijiye.",
              "If it will take more than {days} days, please tell me beforehand."),
            V("अगर {quote} में कुछ कम हो सके, तो मैं आज ही पक्का कर {g_dunga}।",
              "Agar {quote} mein kuch kam ho sake, to main aaj hi pakka kar {g_dunga}.",
              "If something can come off {quote}, I will confirm today itself."),
        ),
        L(
            V("कृपया {phone} पर लिखित अनुमान {ref} भिजवा दीजिए।",
              "Kripya {phone} par likhit anumaan {ref} bhijva dijiye.",
              "Please have the written estimate {ref} sent to {phone}."),
            V("तय हो जाए तो {phone} पर बता दीजिए, मैं {advance} भेज {g_dunga}।",
              "Tay ho jaaye to {phone} par bata dijiye, main {advance} bhej {g_dunga}.",
              "Once it is settled, tell me on {phone} and I will send {advance}."),
        ),
    ])


def b_carpenter(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 35)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), apartment=S.pick(rng, E.APARTMENT),
        locality=S.pick(rng, E.LOCALITY),
        cost=rupees(rng.choice([22000, 35000, 48000, 62000])),
        advance=rupees(rng.choice([6000, 10000, 15000])),
        feet=small(rng.choice([6, 7, 8, 9])),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 9)),
        days=small(rng.choice([7, 10, 15])),
        ref=S.numeric_code(rng, 7, [3, 4], style=st),
        relation=S.pick(rng, E.RELATION_M), **g)


sc_carpenter = Scenario(
    "carpenter_order", "A wardrobe ordered and still not delivered",
    ["amounts", "numbers", "dates", "digits", "negation", "self-correction"],
    b_carpenter,
    [
        L(
            V("{greet}, {name} {g_bol}, अलमारी के काम के बारे में पूछना है।",
              "{greet}, {name} {g_bol}, almaari ke kaam ke baare mein poochhna hai.",
              "{greet}, this is {name}; I want to ask about the wardrobe work."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, {d1} को ऑर्डर दिया था।",
              "{greet}, main {name} {g_bol} {apartment} se, {d1} ko order diya tha.",
              "{greet}, this is {name} from {apartment}; I placed the order on {d1}."),
            V("ऑर्डर नंबर {ref} है, {weeks} हफ़्ते हो गए हैं।",
              "Order number {ref} hai, {weeks} hafte ho gaye hain.",
              "The order number is {ref}, and {weeks} weeks have passed."),
            V("{name} {g_bol}, {advance} देने के बाद से कोई ख़बर नहीं।",
              "{name} {g_bol}, {advance} dene ke baad se koi khabar nahin.",
              "This is {name}; there has been no word since I paid {advance}."),
        ),
        L(
            V("ऑर्डर {ref} है और कुल {cost} तय हुआ था।",
              "Order {ref} hai aur kul {cost} tay hua tha.",
              "The order is {ref} and the total settled was {cost}."),
            V("{d1} को {advance} दे {g_chuka} हूँ, रसीद मेरे पास है।",
              "{d1} ko {advance} de {g_chuka} hoon, raseed mere paas hai.",
              "I paid {advance} on {d1} and I have the receipt."),
        ),
        L(
            V("अलमारी {feet} फ़ुट की बननी थी, नाप आपके आदमी ने ली थी।",
              "Almaari {feet} foot ki banni thi, naap aapke aadmi ne li thi.",
              "The wardrobe was to be {feet} feet, and your man took the measurements."),
            V("{feet} फ़ुट कहा था, नहीं, सॉरी, उससे थोड़ी ज़्यादा लिखवाई थी।",
              "{feet} foot kaha tha, nahin, sorry, usse thodi zyaada likhvaai thi.",
              "I said {feet} feet — no, sorry, I had a little more than that written down."),
        ),
        OPT(
            V("मेरे {relation} {d2} को आ रहे हैं, कमरा तब तक तैयार चाहिए।",
              "Mere {relation} {d2} ko aa rahe hain, kamra tab tak taiyaar chaahiye.",
              "My {relation} is coming on {d2}, and the room has to be ready by then."),
            V("सामान अभी भी डिब्बों में पड़ा है, रखने की जगह नहीं है।",
              "Saamaan abhi bhi dibbon mein pada hai, rakhne ki jagah nahin hai.",
              "The things are still lying in boxes; there is nowhere to put them."),
        ),
        L(
            V("मैंने न नाप बदली, न {cost} में कोई मोल-भाव किया।",
              "Maine na naap badli, na {cost} mein koi mol-bhaav kiya.",
              "I did not change the measurements, and I did not haggle over {cost}."),
            V("{ref} पर जो तय हुआ था, मैं उसी पर आज भी खड़ा हूँ।",
              "{ref} par jo tay hua tha, main usi par aaj bhi khada hoon.",
              "Whatever was settled on {ref}, I still stand by it today."),
        ),
        OPT(
            V("{shop} पर गया तो कहा गया कि लकड़ी नहीं आई।",
              "{shop} par gaya to kaha gaya ki lakdi nahin aayi.",
              "When I went to {shop} I was told the wood had not come."),
            V("हर हफ़्ते नई तारीख़ दे दी जाती है, काम शुरू ही नहीं हुआ।",
              "Har hafte nayi taareekh de di jaati hai, kaam shuru hi nahin hua.",
              "A new date is given every week, and the work has not even started."),
        ),
        OPT(
            V("{locality} में आपका काम देखकर ही ऑर्डर दिया था।",
              "{locality} mein aapka kaam dekhkar hi order diya tha.",
              "I placed the order only after seeing your work in {locality}."),
            V("अब लगता है कहीं और से करवा लेना चाहिए था।",
              "Ab lagta hai kahin aur se karva lena chaahiye tha.",
              "Now I feel I should have had it done somewhere else."),
        ),
        OPT(
            V("अगर {cost} में नहीं बन सकती, तो साफ़ बता दीजिए।",
              "Agar {cost} mein nahin ban sakti, to saaf bata dijiye.",
              "If it cannot be made for {cost}, please say so plainly."),
            V("{advance} लौटा दीजिए, मैं किसी और से करवा {g_lunga}।",
              "{advance} lauta dijiye, main kisi aur se karva {g_lunga}.",
              "Return {advance} and I will get it made by somebody else."),
        ),
        L(
            V("अगर {days} दिन में काम शुरू नहीं हुआ, तो मैं ऑर्डर रद्द कर {g_dunga}।",
              "Agar {days} din mein kaam shuru nahin hua, to main order radd kar {g_dunga}.",
              "If the work does not start within {days} days, I will cancel the order."),
            V("अगर {d2} तक अलमारी लग जाए, तो मैं पूरा {cost} दे {g_dunga}।",
              "Agar {d2} tak almaari lag jaaye, to main poora {cost} de {g_dunga}.",
              "If the wardrobe is fitted by {d2}, I will pay the whole {cost}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} कब तक बनेगा।",
              "Kripya {phone} par bata dijiye ki {ref} kab tak banega.",
              "Please tell me on {phone} by when {ref} will be made."),
            V("तारीख़ पक्की होते ही {phone} पर ख़बर कर दीजिए।",
              "Taareekh pakki hote hi {phone} par khabar kar dijiye.",
              "As soon as a date is fixed, let me know on {phone}."),
        ),
    ])


def b_purifier(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 22)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), appliance=S.pick(rng, E.APPLIANCE),
        apartment=S.pick(rng, E.APARTMENT), locality=S.pick(rng, E.LOCALITY),
        amc=rupees(rng.choice([3200, 4500, 5800])),
        part=rupees(rng.choice([900, 1400, 2200])),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([10, 11]), rng.choice([0, 30]), "subah"),
        visits=small(rng.choice([2, 3, 4])),
        months=small(rng.choice([6, 12, 18])),
        days=small(rng.choice([3, 5, 7])),
        ref=S.alpha_code(rng, 2, 6, [2, 3, 3], style=st), **g)


sc_purifier = Scenario(
    "purifier_amc", "An annual service contract whose visits never happen",
    ["amounts", "numbers", "organisations", "digits", "negation", "condition"],
    b_purifier,
    [
        L(
            V("{greet}, {name} {g_bol}, सालाना सर्विस के बारे में बात करनी है।",
              "{greet}, {name} {g_bol}, saalaana service ke baare mein baat karni hai.",
              "{greet}, this is {name}; I want to talk about the annual service."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, {ref} मेरा अनुबंध नंबर है।",
              "{greet}, main {name} {g_bol} {apartment} se, {ref} mera anubandh number hai.",
              "{greet}, this is {name} from {apartment}; {ref} is my contract number."),
            V("{d1} को {amc} भरकर अनुबंध लिया था, एक भी विज़िट नहीं हुई।",
              "{d1} ko {amc} bharkar anubandh liya tha, ek bhi visit nahin hui.",
              "I took the contract on {d1} by paying {amc}, and not one visit has happened."),
            V("{name} {g_bol}, {appliance} से पानी अब भी ठीक नहीं आ रहा।",
              "{name} {g_bol}, {appliance} se paani ab bhi theek nahin aa raha.",
              "This is {name}; the water from the {appliance} is still not right."),
        ),
        L(
            V("अनुबंध संख्या {ref} है और {amc} पूरे जमा हो चुके हैं।",
              "Anubandh sankhya {ref} hai aur {amc} poore jama ho chuke hain.",
              "The contract number is {ref} and the full {amc} has been paid."),
            V("{ref} में साल भर की {visits} विज़िट लिखी हैं।",
              "{ref} mein saal bhar ki {visits} visit likhi hain.",
              "{ref} says {visits} visits in the year."),
        ),
        L(
            V("{months} महीने हो गए, {visits} में से एक भी विज़िट नहीं हुई।",
              "{months} mahine ho gaye, {visits} mein se ek bhi visit nahin hui.",
              "{months} months have passed and not one of the {visits} visits has happened."),
            V("फ़िल्टर बदलने का समय निकल गया, पानी का स्वाद बदल चुका है।",
              "Filter badalne ka samay nikal gaya, paani ka swaad badal chuka hai.",
              "The time for changing the filter has gone by, and the water tastes different now."),
        ),
        OPT(
            V("{company} के आदमी ने {part} अलग से माँगे थे, यह भी ठीक नहीं।",
              "{company} ke aadmi ne {part} alag se maange the, yah bhi theek nahin.",
              "The man from {company} asked for {part} separately, which is not right either."),
            V("अनुबंध में पुर्ज़े शामिल थे, यह मुझे बेचते समय बताया गया था।",
              "Anubandh mein purze shaamil the, yah mujhe bechte samay bataaya gaya tha.",
              "Parts were included in the contract; I was told so when it was sold to me."),
        ),
        L(
            V("मैंने न कभी विज़िट मना की, न कोई तारीख़ टाली।",
              "Maine na kabhi visit mana ki, na koi taareekh taali.",
              "I have never refused a visit, and never put off a date."),
            V("{apartment} में कोई न कोई हमेशा घर पर रहता है।",
              "{apartment} mein koi na koi hamesha ghar par rehta hai.",
              "Somebody is always at home in {apartment}."),
        ),
        OPT(
            V("{locality} में और लोगों का भी यही अनुभव है।",
              "{locality} mein aur logon ka bhi yahi anubhav hai.",
              "Others in {locality} have had the same experience."),
            V("फ़ोन करने पर हर बार शिकायत नंबर दे दिया जाता है।",
              "Phone karne par har baar shikaayat number de diya jaata hai.",
              "Every time I ring, I am simply given a complaint number."),
        ),
        OPT(
            V("{d2} को भी एक आदमी आने वाला था, नहीं आया।",
              "{d2} ko bhi ek aadmi aane waala tha, nahin aaya.",
              "A man was supposed to come on {d2} as well, and did not."),
            V("{time} तक इंतज़ार करता रहा, फिर दफ़्तर निकल गया।",
              "{time} tak intazaar karta raha, phir daftar nikal gaya.",
              "I waited until {time} and then left for the office."),
        ),
        OPT(
            V("{amc} वापस नहीं चाहिए, बस विज़िट हो जाएँ।",
              "{amc} waapas nahin chaahiye, bas visit ho jaayen.",
              "I do not want {amc} back; I just want the visits to happen."),
            V("अगर {part} अलग से लगने हैं, तो पहले बता दीजिए।",
              "Agar {part} alag se lagne hain, to pehle bata dijiye.",
              "If {part} is to be charged separately, tell me in advance."),
        ),
        L(
            V("अगर {days} दिन में कोई नहीं आया, तो मैं उपभोक्ता मंच जा {g_jaunga}।",
              "Agar {days} din mein koi nahin aaya, to main upbhokta manch ja {g_jaunga}.",
              "If nobody comes within {days} days, I will go to the consumer forum."),
            V("अगर {visits} विज़िट नहीं हो सकतीं, तो {amc} का हिसाब कर दीजिए।",
              "Agar {visits} visit nahin ho saktin, to {amc} ka hisaab kar dijiye.",
              "If {visits} visits are not possible, then settle the account for {amc}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर कब आएँगे।",
              "Kripya {phone} par bata dijiye ki {ref} par kab aayenge.",
              "Please tell me on {phone} when you will come for {ref}."),
            V("आदमी भेजने से पहले {phone} पर समय बता दीजिए।",
              "Aadmi bhejne se pehle {phone} par samay bata dijiye.",
              "Before sending a man, tell me the time on {phone}."),
        ),
    ])


def b_salon(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 18)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), locality=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY), relative=S.person(rng, "f"),
        package=rupees(rng.choice([3500, 5000, 7500, 11000])),
        advance=rupees(rng.choice([1000, 1500, 2500])),
        people=small(rng.choice([3, 4, 5, 6])),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([8, 9, 10]), rng.choice([0, 30]), "subah"),
        hours=small(rng.choice([2, 3, 4])),
        days=small(rng.choice([3, 5, 7])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st), **g)


sc_salon = Scenario(
    "salon_booking", "Booking a salon package before a wedding",
    ["times", "amounts", "numbers", "names", "negation", "condition"],
    b_salon,
    [
        L(
            V("{greet}, {name} {g_bol}, {d1} के लिए बुकिंग करवानी है।",
              "{greet}, {name} {g_bol}, {d1} ke liye booking karvaani hai.",
              "{greet}, this is {name}; I need to make a booking for {d1}."),
            V("{greet}, मैं {name} {g_bol} {locality} से, {people} लोगों के लिए चाहिए।",
              "{greet}, main {name} {g_bol} {locality} se, {people} logon ke liye chaahiye.",
              "{greet}, this is {name} from {locality}; it is needed for {people} people."),
            V("{d1} को घर में शादी है, {time} से तैयारी शुरू करनी है।",
              "{d1} ko ghar mein shaadi hai, {time} se taiyaari shuru karni hai.",
              "There is a wedding at home on {d1}, and preparations start at {time}."),
            V("{name} {g_bol}, {package} वाला पैकेज देखा था आपके यहाँ।",
              "{name} {g_bol}, {package} waala package dekha tha aapke yahaan.",
              "This is {name}; I saw the package at {package} at your place."),
        ),
        L(
            V("{d1} को {time} पर {people} लोगों की बुकिंग चाहिए।",
              "{d1} ko {time} par {people} logon ki booking chaahiye.",
              "I need a booking for {people} people at {time} on {d1}."),
            V("{package} वाला पैकेज ठीक रहेगा, उसी के हिसाब से बता दीजिए।",
              "{package} waala package theek rahega, usi ke hisaab se bata dijiye.",
              "The package at {package} will do; please work it out on that basis."),
        ),
        L(
            V("दुल्हन मेरी {relative} हैं, उनका काम सबसे पहले होना चाहिए।",
              "Dulhan meri {relative} hain, unka kaam sabse pehle hona chaahiye.",
              "The bride is my {relative}, and her work should be done first."),
            V("{hours} घंटे में सबका काम निपट जाएगा या ज़्यादा लगेंगे?",
              "{hours} ghante mein sabka kaam nipat jaayega ya zyaada lagenge?",
              "Will everyone be finished in {hours} hours, or will it take longer?"),
        ),
        OPT(
            V("{locality} में ही आना होगा, घर पर ही सब तैयार होंगे।",
              "{locality} mein hi aana hoga, ghar par hi sab taiyaar honge.",
              "You will have to come to {locality}; everyone will get ready at home."),
            V("घर पर आने का अलग से कुछ लगेगा तो बता दीजिए।",
              "Ghar par aane ka alag se kuch lagega to bata dijiye.",
              "If there is a separate charge for coming home, please tell me."),
        ),
        L(
            V("{people} से ज़्यादा लोग नहीं होंगे, यह पक्का है।",
              "{people} se zyaada log nahin honge, yah pakka hai.",
              "There will not be more than {people} people; that is certain."),
            V("न किसी को रंग करवाना है, न कुछ भारी काम चाहिए।",
              "Na kisi ko rang karvaana hai, na kuch bhaari kaam chaahiye.",
              "Nobody wants colouring, and no heavy work is needed."),
        ),
        OPT(
            V("{advance} अभी भेज {g_dunga}, बाक़ी {d1} को दे {g_dunga}।",
              "{advance} abhi bhej {g_dunga}, baaki {d1} ko de {g_dunga}.",
              "I will send {advance} now and give the rest on {d1}."),
            V("{shop} का काम {city} में अच्छा माना जाता है, इसलिए पूछ {g_raha} हूँ।",
              "{shop} ka kaam {city} mein achchha maana jaata hai, isliye poochh {g_raha} hoon.",
              "{shop}'s work is well thought of in {city}, which is why I am asking."),
        ),
        OPT(
            V("{time} से पहले आ सकें तो और अच्छा रहेगा।",
              "{time} se pehle aa saken to aur achchha rahega.",
              "If you can come before {time}, that would be even better."),
            V("सामान आप लाएँगे या हमें कुछ रखना होगा?",
              "Saamaan aap laayenge ya hamein kuch rakhna hoga?",
              "Will you bring the material, or do we need to keep something ready?"),
        ),
        OPT(
            V("{d2} को एक बार आकर देख लीजिए तो तय करना आसान होगा।",
              "{d2} ko ek baar aakar dekh lijiye to tay karna aasaan hoga.",
              "If you come and look once on {d2}, it will be easier to decide."),
            V("{package} में क्या-क्या शामिल है, वह लिखकर भेज दीजिए।",
              "{package} mein kya-kya shaamil hai, wah likhkar bhej dijiye.",
              "Please write down and send what is included in {package}."),
        ),
        L(
            V("अगर {d1} को {time} की जगह नहीं है, तो अभी बता दीजिए।",
              "Agar {d1} ko {time} ki jagah nahin hai, to abhi bata dijiye.",
              "If {time} on {d1} is not available, please tell me now."),
            V("अगर {package} में {people} लोग आ जाएँ, तो मैं आज ही पक्का कर {g_dunga}।",
              "Agar {package} mein {people} log aa jaayen, to main aaj hi pakka kar {g_dunga}.",
              "If {people} people fit within {package}, I will confirm today itself."),
        ),
        L(
            V("कृपया {phone} पर बुकिंग नंबर {ref} भिजवा दीजिए।",
              "Kripya {phone} par booking number {ref} bhijva dijiye.",
              "Please have the booking number {ref} sent to {phone}."),
            V("पक्का होते ही {phone} पर मैसेज कर दीजिए।",
              "Pakka hote hi {phone} par message kar dijiye.",
              "Once it is confirmed, please send a message to {phone}."),
        ),
    ])


SCENARIOS = [sc_pest, sc_painter, sc_carpenter, sc_purifier, sc_salon]
