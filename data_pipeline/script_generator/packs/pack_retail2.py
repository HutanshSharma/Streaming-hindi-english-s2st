# Shops, second set: furniture, footwear, jewellery, mobile accessories.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_furniture(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 40)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), apartment=S.pick(rng, E.APARTMENT),
        city=S.pick(rng, E.CITY), relation=S.pick(rng, E.RELATION_M),
        cost=rupees(rng.choice([18000, 32000, 48000, 72000])),
        advance=rupees(rng.choice([5000, 9000, 15000])),
        pieces=small(rng.choice([2, 3, 4])),
        order=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 9)),
        days=small(rng.choice([5, 7, 10])), **g)


sc_furniture = Scenario(
    "furniture_order", "Furniture ordered for a new house and still not delivered",
    ["amounts", "numbers", "organisations", "digits", "negation", "condition"],
    b_furniture,
    [
        L(
            V("{greet}, {name} {g_bol}, फ़र्नीचर अब तक नहीं आया।",
              "{greet}, {name} {g_bol}, furniture ab tak nahin aaya.",
              "{greet}, this is {name}; the furniture has still not come."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, ऑर्डर {order} है।",
              "{greet}, main {name} {g_bol} {apartment} se, order {order} hai.",
              "{greet}, this is {name} from {apartment}; the order is {order}."),
            V("{d1} को {pieces} चीज़ों का ऑर्डर दिया था।",
              "{d1} ko {pieces} cheezon ka order diya tha.",
              "On {d1} I ordered {pieces} items."),
            V("{name} {g_bol}, {advance} दे {g_chuka} हूँ, कुछ नहीं मिला।",
              "{name} {g_bol}, {advance} de {g_chuka} hoon, kuch nahin mila.",
              "This is {name}; I have paid {advance} and received nothing."),
        ),
        L(
            V("ऑर्डर संख्या {order} है और कुल {cost} तय हुआ था।",
              "Order sankhya {order} hai aur kul {cost} tay hua tha.",
              "The order number is {order} and the total settled was {cost}."),
            V("{advance} {d1} को ही दे चुका था, रसीद मेरे पास है।",
              "{advance} {d1} ko hi de chuka tha, raseed mere paas hai.",
              "I had paid {advance} on {d1} itself, and I have the receipt."),
        ),
        L(
            V("{weeks} हफ़्ते में हर बार नई तारीख़ दी गई है।",
              "{weeks} hafte mein har baar nayi taareekh di gayi hai.",
              "In {weeks} weeks a new date has been given every time."),
            V("नया घर ख़ाली पड़ा है, बैठने तक की जगह नहीं।",
              "Naya ghar khaali pada hai, baithne tak ki jagah nahin.",
              "The new house is lying empty; there is not even a place to sit."),
        ),
        OPT(
            V("मेरे {relation} {d2} को आ रहे हैं।",
              "Mere {relation} {d2} ko aa rahe hain.",
              "My {relation} is coming on {d2}."),
            V("तब तक कुछ तो लग जाना चाहिए।",
              "Tab tak kuch to lag jaana chaahiye.",
              "Something at least should be in place by then."),
        ),
        L(
            V("मैंने न नाप बदली, न कोई नई माँग रखी।",
              "Maine na naap badli, na koi nayi maang rakhi.",
              "I did not change the measurements, nor make any new demand."),
            V("{order} पर जो तय हुआ था, मैं उसी पर खड़ा हूँ।",
              "{order} par jo tay hua tha, main usi par khada hoon.",
              "Whatever was settled on {order}, I stand by it."),
        ),
        OPT(
            V("{shop} पर {g_jata} हूँ तो कहा जाता है कि लकड़ी नहीं आई।",
              "{shop} par {g_jata} hoon to kaha jaata hai ki lakdi nahin aayi.",
              "When I go to {shop} I am told the wood has not come."),
            V("पहले यह बात क्यों नहीं बताई गई?",
              "Pehle yah baat kyon nahin bataai gayi?",
              "Why was this not said earlier?"),
        ),
        OPT(
            V("{pieces} में से एक भी मिल जाए, तो काम शुरू हो जाए।",
              "{pieces} mein se ek bhi mil jaaye, to kaam shuru ho jaaye.",
              "If even one of the {pieces} comes, a start can be made."),
            V("बाक़ी बाद में ले {g_lunga}, कोई जल्दी नहीं।",
              "Baaki baad mein le {g_lunga}, koi jaldi nahin.",
              "I will take the rest later; there is no hurry for those."),
        ),
        OPT(
            V("अगर {cost} में नहीं बन सकता, तो साफ़ बता दीजिए।",
              "Agar {cost} mein nahin ban sakta, to saaf bata dijiye.",
              "If it cannot be made for {cost}, please say so plainly."),
            V("{advance} लौटा दीजिए, मैं {city} में कहीं और देख {g_lunga}।",
              "{advance} lauta dijiye, main {city} mein kahin aur dekh {g_lunga}.",
              "Return {advance} and I will look elsewhere in {city}."),
        ),
        L(
            V("अगर {days} दिन में कुछ नहीं आया, तो मैं ऑर्डर रद्द कर {g_dunga}।",
              "Agar {days} din mein kuch nahin aaya, to main order radd kar {g_dunga}.",
              "If nothing comes within {days} days, I will cancel the order."),
            V("अगर {d2} तक लग जाए, तो मैं पूरा {cost} दे {g_dunga}।",
              "Agar {d2} tak lag jaaye, to main poora {cost} de {g_dunga}.",
              "If it is fitted by {d2}, I will pay the whole {cost}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {order} कब तक आएगा।",
              "Kripya {phone} par bata dijiye ki {order} kab tak aayega.",
              "Please tell me on {phone} by when {order} will come."),
            V("भेजने से पहले {phone} पर ख़बर कर दीजिए।",
              "Bhejne se pehle {phone} par khabar kar dijiye.",
              "Before sending, let me know on {phone}."),
        ),
    ])


def b_footwear(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY),
        price=rupees(rng.choice([1400, 2200, 3500, 5000])),
        bill=S.numeric_code(rng, 6, [3, 3], style=st),
        months=small(rng.choice([2, 3, 4])),
        warranty=small(rng.choice([6, 9, 12])),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([3, 5, 7])), **g)


sc_footwear = Scenario(
    "footwear_warranty", "Shoes coming apart inside the warranty period",
    ["products", "amounts", "numbers", "digits", "negation", "self-correction"],
    b_footwear,
    [
        L(
            V("{greet}, {name} {g_bol}, जूते जल्दी ख़राब हो गए हैं।",
              "{greet}, {name} {g_bol}, joote jaldi kharaab ho gaye hain.",
              "{greet}, this is {name}; a pair of shoes has worn out quickly."),
            V("{greet}, मैं {name} {g_bol} {locality} से, बिल {bill} मेरा है।",
              "{greet}, main {name} {g_bol} {locality} se, bill {bill} mera hai.",
              "{greet}, this is {name} from {locality}; bill {bill} is mine."),
            V("{d1} को {price} में लिए थे, {months} महीने हो गए।",
              "{d1} ko {price} mein liye the, {months} mahine ho gaye.",
              "I bought them for {price} on {d1}, and {months} months have passed."),
            V("{name} {g_bol}, तल्ला अलग होने लगा है।",
              "{name} {g_bol}, talla alag hone laga hai.",
              "This is {name}; the sole has started coming away."),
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
            V("रोज़ {g_pehanta} हूँ, पर कोई भारी काम नहीं करता।",
              "Roz {g_pehanta} hoon, par koi bhaari kaam nahin karta.",
              "I wear them daily, but do no heavy work in them."),
            V("{months} महीने थे, नहीं, सॉरी, उससे भी कम हुए हैं।",
              "{months} mahine the, nahin, sorry, usse bhi kam hue hain.",
              "It was {months} months — no, sorry, even less than that."),
        ),
        OPT(
            V("पानी में भी नहीं भिगोए, न धूप में रखे।",
              "Paani mein bhi nahin bhigoye, na dhoop mein rakhe.",
              "They were not soaked in water, nor left in the sun."),
            V("घर में सब ध्यान से रखते हैं।",
              "Ghar mein sab dhyaan se rakhte hain.",
              "Everyone at home keeps things carefully."),
        ),
        L(
            V("{bill} पर वारंटी की बात साफ़ लिखी है।",
              "{bill} par warranty ki baat saaf likhi hai.",
              "The warranty is clearly written on {bill}."),
            V("न कोई शर्त बताई गई थी, न कुछ छिपाया गया था।",
              "Na koi shart bataai gayi thi, na kuch chhupaaya gaya tha.",
              "No condition was stated and nothing was concealed."),
        ),
        OPT(
            V("{shop} पर दिखाया तो कहा गया कि इस्तेमाल ज़्यादा था।",
              "{shop} par dikhaaya to kaha gaya ki istemaal zyaada tha.",
              "When I showed them at {shop}, I was told they had been used too much."),
            V("{months} महीने में कितना इस्तेमाल होता है, यही सवाल है।",
              "{months} mahine mein kitna istemaal hota hai, yahi sawaal hai.",
              "How much use happens in {months} months — that is the question."),
        ),
        OPT(
            V("{city} में इसी कंपनी के और लोगों से भी पूछा।",
              "{city} mein isi company ke aur logon se bhi poochha.",
              "I asked others with the same brand in {city} too."),
            V("उनके साथ ऐसा नहीं हुआ।",
              "Unke saath aisa nahin hua.",
              "It has not happened to them."),
        ),
        OPT(
            V("या तो बदल दीजिए, या {price} लौटा दीजिए।",
              "Ya to badal dijiye, ya {price} lauta dijiye.",
              "Either replace them, or return {price}."),
            V("मरम्मत करवा दीजिए, तो भी चल जाएगा।",
              "Marammat karva dijiye, to bhi chal jaayega.",
              "Getting them repaired would also do."),
        ),
        L(
            V("अगर {days} दिन में कुछ नहीं हुआ, तो मैं शिकायत कर {g_dunga}।",
              "Agar {days} din mein kuch nahin hua, to main shikaayat kar {g_dunga}.",
              "If nothing happens within {days} days, I will complain."),
            V("अगर {d2} तक बदल जाएँ, तो कोई शिकायत नहीं रहेगी।",
              "Agar {d2} tak badal jaayen, to koi shikaayat nahin rahegi.",
              "If they are replaced by {d2}, there will be no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {bill} पर क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki {bill} par kya tay hua.",
              "Please tell me on {phone} what has been settled on {bill}."),
            V("तय होते ही {phone} पर ख़बर कर दीजिए।",
              "Tay hote hi {phone} par khabar kar dijiye.",
              "As soon as it is settled, let me know on {phone}."),
        ),
    ])


def b_jewellery(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), city=S.pick(rng, E.CITY),
        relation=S.pick(rng, E.RELATION_F),
        grams=small(rng.choice([12, 20, 32, 45])),
        rate=rupees(rng.choice([5800, 6400, 7200])),
        total=S.lakh_amount(rng, 1, 4)[0],
        making=rupees(rng.choice([8000, 14000, 22000])),
        bill=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([5, 7, 10])), **g)


sc_jewellery = Scenario(
    "jewellery_order", "Ordering jewellery for a wedding and settling the charges",
    ["amounts", "numbers", "products", "digits", "negation", "condition"],
    b_jewellery,
    [
        L(
            V("{greet}, {name} {g_bol}, गहने बनवाने हैं।",
              "{greet}, {name} {g_bol}, gehne banvaane hain.",
              "{greet}, this is {name}; I need jewellery made."),
            V("{greet}, मैं {name} {g_bol} {city} से, {d1} को शादी है।",
              "{greet}, main {name} {g_bol} {city} se, {d1} ko shaadi hai.",
              "{greet}, this is {name} from {city}; there is a wedding on {d1}."),
            V("क़रीब {grams} ग्राम का सेट चाहिए।",
              "Kareeb {grams} gram ka set chaahiye.",
              "A set of about {grams} grams is needed."),
            V("{name} {g_bol}, भाव {rate} प्रति ग्राम सुना है।",
              "{name} {g_bol}, bhaav {rate} prati gram suna hai.",
              "This is {name}; I hear the rate is {rate} a gram."),
        ),
        L(
            V("{grams} ग्राम का सेट चाहिए, {d1} से पहले।",
              "{grams} gram ka set chaahiye, {d1} se pehle.",
              "A {grams} gram set is needed, before {d1}."),
            V("{rate} के हिसाब से कुल {total} के आसपास बैठेगा?",
              "{rate} ke hisaab se kul {total} ke aaspaas baithega?",
              "At {rate} will the total come to around {total}?"),
        ),
        L(
            V("मेरी {relation} की शादी है, सब कुछ ठीक होना चाहिए।",
              "Meri {relation} ki shaadi hai, sab kuch theek hona chaahiye.",
              "It is my {relation}'s wedding, and everything must be right."),
            V("बनवाई का {making} अलग से लगेगा क्या?",
              "Banvaai ka {making} alag se lagega kya?",
              "Will the making charge of {making} be separate?"),
        ),
        OPT(
            V("हॉलमार्क ज़रूर होना चाहिए, यह मेरी शर्त है।",
              "Hallmark zaroor hona chaahiye, yah meri shart hai.",
              "It must carry a hallmark; that is my condition."),
            V("बिल भी पूरा चाहिए, नक़द का सवाल नहीं।",
              "Bill bhi poora chaahiye, nakad ka sawaal nahin.",
              "A full bill is needed too; there is no question of cash."),
        ),
        L(
            V("{grams} ग्राम से कम नहीं चाहिए, और न ज़्यादा।",
              "{grams} gram se kam nahin chaahiye, aur na zyaada.",
              "I want neither less than {grams} grams nor more."),
            V("न कोई पत्थर जड़वाना है, न कोई नक़्क़ाशी।",
              "Na koi patthar jadvaana hai, na koi nakkaashi.",
              "No stones are to be set, and no engraving."),
        ),
        OPT(
            V("पुराने गहने देकर बदलवा {g_sakta} क्या?",
              "Puraane gehne dekar badalva {g_sakta} kya?",
              "Can I exchange old jewellery against it?"),
            V("उसका भाव कैसे लगेगा, वह भी बता दीजिए।",
              "Uska bhaav kaise lagega, wah bhi bata dijiye.",
              "Do tell me how that would be valued."),
        ),
        OPT(
            V("{shop} से पहले भी ले {g_chuka} हूँ।",
              "{shop} se pehle bhi le {g_chuka} hoon.",
              "I have bought from {shop} before."),
            V("तब सब ठीक रहा था, इसीलिए फिर आया।",
              "Tab sab theek raha tha, isiliye phir aaya.",
              "Everything was fine then, which is why I came again."),
        ),
        OPT(
            V("अगर {making} कम हो सके, तो बता दीजिए।",
              "Agar {making} kam ho sake, to bata dijiye.",
              "If the {making} can come down, do tell me."),
            V("बाक़ी भाव पर मैं कोई मोल-भाव नहीं कर {g_raha}।",
              "Baaki bhaav par main koi mol-bhaav nahin kar {g_raha}.",
              "On the rate itself I am not haggling."),
        ),
        L(
            V("अगर {days} दिन में तैयार न हो, तो {d1} निकल जाएगी।",
              "Agar {days} din mein taiyaar na ho, to {d1} nikal jaayegi.",
              "If it is not ready within {days} days, {d1} will go past."),
            V("अगर {total} पर बात बन जाए, तो मैं {d2} को ही पक्का कर {g_dunga}।",
              "Agar {total} par baat ban jaaye, to main {d2} ko hi pakka kar {g_dunga}.",
              "If it is agreed at {total}, I will confirm on {d2} itself."),
        ),
        L(
            V("कृपया {phone} पर बिल {bill} का अनुमान भिजवा दीजिए।",
              "Kripya {phone} par bill {bill} ka anumaan bhijva dijiye.",
              "Please send the estimate for {bill} to {phone}."),
            V("तैयार होते ही {phone} पर ख़बर कर दीजिए।",
              "Taiyaar hote hi {phone} par khabar kar dijiye.",
              "As soon as it is ready, let me know on {phone}."),
        ),
    ])


def b_accessory(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 15)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), gadget=S.pick(rng, E.GADGET),
        city=S.pick(rng, E.CITY),
        price=rupees(rng.choice([800, 1500, 2600, 4200])),
        bill=S.numeric_code(rng, 6, [3, 3], style=st),
        days_used=small(rng.choice([4, 7, 12])),
        warranty=small(rng.choice([3, 6, 12])),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([2, 3, 5])), **g)


sc_accessory = Scenario(
    "accessory_faulty", "A charger that stopped working within days",
    ["products", "amounts", "numbers", "digits", "negation", "condition"],
    b_accessory,
    [
        L(
            V("{greet}, {name} {g_bol}, चार्जर कुछ ही दिन में ख़राब हो गया।",
              "{greet}, {name} {g_bol}, charger kuch hi din mein kharaab ho gaya.",
              "{greet}, this is {name}; a charger stopped working within days."),
            V("{greet}, मैं {name} {g_bol} {city} से, बिल {bill} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, bill {bill} mera hai.",
              "{greet}, this is {name} from {city}; bill {bill} is mine."),
            V("{d1} को {price} में लिया था, {days_used} दिन चला।",
              "{d1} ko {price} mein liya tha, {days_used} din chala.",
              "I bought it for {price} on {d1}, and it lasted {days_used} days."),
            V("{name} {g_bol}, अब बिलकुल चार्ज नहीं कर रहा।",
              "{name} {g_bol}, ab bilkul charge nahin kar raha.",
              "This is {name}; now it does not charge at all."),
        ),
        L(
            V("बिल संख्या {bill} है और वारंटी {warranty} महीने की थी।",
              "Bill sankhya {bill} hai aur warranty {warranty} mahine ki thi.",
              "The bill number is {bill} and the warranty was {warranty} months."),
            V("{days_used} दिन ही चला, वारंटी तो दूर की बात है।",
              "{days_used} din hi chala, warranty to door ki baat hai.",
              "It lasted only {days_used} days; the warranty is far from over."),
        ),
        L(
            V("{gadget} के साथ ही इस्तेमाल कर {g_raha} था।",
              "{gadget} ke saath hi istemaal kar {g_raha} tha.",
              "I was using it only with the {gadget}."),
            V("न कोई तार खींचा, न कहीं गिराया।",
              "Na koi taar kheencha, na kahin giraaya.",
              "No cable was yanked, and it was not dropped."),
        ),
        OPT(
            V("डिब्बा और बिल, दोनों मेरे पास हैं।",
              "Dibba aur bill, donon mere paas hain.",
              "I have both the box and the bill."),
            V("कुछ भी फेंका नहीं, सब संभालकर रखा है।",
              "Kuch bhi phenka nahin, sab sambhaalkar rakha hai.",
              "Nothing was thrown away; everything is kept safe."),
        ),
        L(
            V("{bill} पर वारंटी साफ़ लिखी है, पढ़ लीजिए।",
              "{bill} par warranty saaf likhi hai, padh lijiye.",
              "The warranty is clearly written on {bill}; please read it."),
            V("न कोई शर्त बताई गई थी, न कुछ छिपाया गया था।",
              "Na koi shart bataai gayi thi, na kuch chhupaaya gaya tha.",
              "No condition was stated and nothing was concealed."),
        ),
        OPT(
            V("{shop} पर गया तो कहा गया कि कंपनी देखेगी।",
              "{shop} par gaya to kaha gaya ki company dekhegi.",
              "When I went to {shop} I was told the company would handle it."),
            V("कंपनी कहती है कि दुकान से ही बदलेगा।",
              "Company kehti hai ki dukaan se hi badlega.",
              "The company says the shop must replace it."),
        ),
        OPT(
            V("{price} कोई बड़ी रक़म नहीं है, पर बात ठीक नहीं।",
              "{price} koi badi rakam nahin hai, par baat theek nahin.",
              "{price} is not a large sum, but this is not right."),
            V("{days_used} दिन में ख़राब होना तो ठीक नहीं।",
              "{days_used} din mein kharaab hona to theek nahin.",
              "Failing in {days_used} days is simply not acceptable."),
        ),
        OPT(
            V("या तो बदल दीजिए, या {price} लौटा दीजिए।",
              "Ya to badal dijiye, ya {price} lauta dijiye.",
              "Either replace it, or return {price}."),
            V("दोनों में से कुछ भी चलेगा।",
              "Donon mein se kuch bhi chalega.",
              "Either will do."),
        ),
        L(
            V("अगर {days} दिन में नहीं बदला, तो मैं शिकायत कर {g_dunga}।",
              "Agar {days} din mein nahin badla, to main shikaayat kar {g_dunga}.",
              "If it is not replaced within {days} days, I will complain."),
            V("अगर {d2} तक नया मिल जाए, तो बात यहीं ख़त्म।",
              "Agar {d2} tak naya mil jaaye, to baat yahin khatm.",
              "If I get a new one by {d2}, the matter ends here."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {bill} पर क्या करेंगे।",
              "Kripya {phone} par bata dijiye ki {bill} par kya karenge.",
              "Please tell me on {phone} what you will do about {bill}."),
            V("तय होते ही {phone} पर ख़बर कर दीजिए।",
              "Tay hote hi {phone} par khabar kar dijiye.",
              "As soon as it is settled, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_furniture, sc_footwear, sc_jewellery, sc_accessory]
