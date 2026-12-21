# Moving goods: packers, truck hire, cold storage, bulk supply, freight claims.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_movers(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), city=S.pick(rng, E.CITY),
        other=S.pick(rng, E.CITY), apartment=S.pick(rng, E.APARTMENT),
        appliance=S.pick(rng, E.APPLIANCE),
        quote=rupees(rng.choice([18000, 26000, 35000, 48000])),
        extra=rupees(rng.choice([3000, 5000, 8000])),
        advance=rupees(rng.choice([4000, 6000, 10000])),
        ref=S.alpha_code(rng, 2, 7, [2, 3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([8, 9, 10]), rng.choice([0, 30]), "subah"),
        boxes=small(rng.choice([18, 24, 32, 40])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_movers = Scenario(
    "packers_movers", "A household move charged above the quote",
    ["places", "amounts", "numbers", "times", "negation", "self-correction"],
    b_movers,
    [
        L(
            V("{greet}, {name} {g_bol}, सामान की शिफ़्टिंग को लेकर बात करनी है।",
              "{greet}, {name} {g_bol}, saamaan ki shifting ko lekar baat karni hai.",
              "{greet}, this is {name}; I need to talk about a household move."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, {city} से {other} जाना है।",
              "{greet}, main {name} {g_bol} {apartment} se, {city} se {other} jaana hai.",
              "{greet}, this is {name} from {apartment}; the move is from {city} to {other}."),
            V("बुकिंग संख्या {ref} है, {d1} को सामान उठना था।",
              "Booking sankhya {ref} hai, {d1} ko saamaan uthna tha.",
              "The booking number is {ref}, and the goods were to be lifted on {d1}."),
            V("{name} {g_bol}, {quote} का भाव दिया गया था, अब और माँगा जा रहा है।",
              "{name} {g_bol}, {quote} ka bhaav diya gaya tha, ab aur maanga ja raha hai.",
              "This is {name}; a quote of {quote} was given, and now more is being asked for."),
        ),
        L(
            V("बुकिंग {ref} पर {quote} लिखा गया था, काग़ज़ मेरे पास है।",
              "Booking {ref} par {quote} likha gaya tha, kaagaz mere paas hai.",
              "{quote} was written on booking {ref}, and I have the paper."),
            V("{advance} {d1} को ही दे {g_chuka} हूँ, रसीद भी मिली है।",
              "{advance} {d1} ko hi de {g_chuka} hoon, raseed bhi mili hai.",
              "I paid {advance} on {d1} itself, and I have a receipt."),
        ),
        L(
            V("अब {extra} और माँगे जा रहे हैं, कारण कोई नहीं बता रहा।",
              "Ab {extra} aur maange ja rahe hain, kaaran koi nahin bata raha.",
              "Now {extra} more is being demanded, and nobody gives a reason."),
            V("{extra} कहा था, नहीं, सॉरी, उससे भी कुछ ज़्यादा माँगा गया।",
              "{extra} kaha tha, nahin, sorry, usse bhi kuch zyaada maanga gaya.",
              "{extra} was said — no, sorry, somewhat more than that was demanded."),
        ),
        OPT(
            V("सामान में {boxes} डिब्बे और एक {appliance} है, यही बताया था।",
              "Saamaan mein {boxes} dibbe aur ek {appliance} hai, yahi bataaya tha.",
              "The goods are {boxes} boxes and one {appliance}, which is what I had told you."),
            V("गिनती में कुछ भी ज़्यादा नहीं निकला, सब पहले जैसा ही है।",
              "Ginti mein kuch bhi zyaada nahin nikla, sab pehle jaisa hi hai.",
              "Nothing extra turned up in the count; it is all as stated."),
        ),
        L(
            V("मैंने न सामान बढ़ाया, न {apartment} की मंज़िल छिपाई।",
              "Maine na saamaan badhaaya, na {apartment} ki manzil chhupaai.",
              "I did not add to the goods, and I did not hide which floor {apartment} is on."),
            V("{ref} में लिफ़्ट और दूरी, दोनों की जानकारी दे {g_chuka} था।",
              "{ref} mein lift aur doori, donon ki jaankaari de {g_chuka} tha.",
              "On {ref} I had given details of both the lift and the distance."),
        ),
        OPT(
            V("{time} पर गाड़ी आनी थी, वह भी तीन घंटे देर से आई।",
              "{time} par gaadi aani thi, wah bhi teen ghante der se aayi.",
              "The vehicle was to come at {time}, and it came three hours late."),
            V("पूरा दिन {apartment} में इंतज़ार करना पड़ा।",
              "Poora din {apartment} mein intazaar karna pada.",
              "I had to wait the whole day at {apartment}."),
        ),
        OPT(
            V("{other} में {d2} तक पहुँचना ज़रूरी है, बच्चों का स्कूल खुल रहा है।",
              "{other} mein {d2} tak pahunchna zaroori hai, bachchon ka school khul raha hai.",
              "We must reach {other} by {d2}; the children's school is opening."),
            V("अगर सामान देर से पहुँचा, तो बहुत दिक़्क़त होगी।",
              "Agar saamaan der se pahuncha, to bahut dikkat hogi.",
              "If the goods arrive late, it will be a great difficulty."),
        ),
        OPT(
            V("{appliance} के लिए अलग पैकिंग का पैसा भी {quote} में था।",
              "{appliance} ke liye alag packing ka paisa bhi {quote} mein tha.",
              "The separate packing charge for the {appliance} was also inside {quote}."),
            V("{company} के आदमी ने ख़ुद आकर नाप-जोख की थी।",
              "{company} ke aadmi ne khud aakar naap-jokh ki thi.",
              "The man from {company} came himself and took the measure of it."),
        ),
        L(
            V("अगर {extra} पर अड़े रहे, तो मैं बुकिंग रद्द करवा {g_dunga}।",
              "Agar {extra} par ade rahe, to main booking radd karva {g_dunga}.",
              "If you insist on {extra}, I will have the booking cancelled."),
            V("अगर {quote} पर ही काम हो जाए, तो {days} दिन में सब निपट जाएगा।",
              "Agar {quote} par hi kaam ho jaaye, to {days} din mein sab nipat jaayega.",
              "If the work is done at {quote}, everything will be over in {days} days."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki {ref} par kya tay hua.",
              "Please tell me on {phone} what has been decided on {ref}."),
            V("गाड़ी भेजने से पहले {phone} पर समय बता दीजिए।",
              "Gaadi bhejne se pehle {phone} par samay bata dijiye.",
              "Before sending the vehicle, tell me the time on {phone}."),
        ),
    ])


def b_truck(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), city=S.pick(rng, E.CITY),
        other=S.pick(rng, E.CITY), village=S.pick(rng, E.VILLAGE),
        reg=S.vehicle_reg(rng, st),
        freight=rupees(rng.choice([12000, 18000, 26000, 34000])),
        advance=rupees(rng.choice([3000, 5000, 8000])),
        tonnes=small(rng.choice([6, 9, 12, 16])),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([5, 6, 7]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([2, 3, 5])),
        crop=S.pick(rng, E.CROP), **g)


sc_truck = Scenario(
    "truck_booking", "Hiring a truck to move a consignment",
    ["places", "amounts", "numbers", "times", "negation", "condition"],
    b_truck,
    [
        L(
            V("{greet}, {name} {g_bol}, एक ट्रक बुक करवाना है।",
              "{greet}, {name} {g_bol}, ek truck book karvaana hai.",
              "{greet}, this is {name}; I need to book a truck."),
            V("{greet}, मैं {name} {g_bol} {village} से, {city} तक माल भेजना है।",
              "{greet}, main {name} {g_bol} {village} se, {city} tak maal bhejna hai.",
              "{greet}, this is {name} from {village}; goods have to go to {city}."),
            V("{tonnes} टन का माल है, {d1} को उठवाना है।",
              "{tonnes} tan ka maal hai, {d1} ko uthvaana hai.",
              "It is {tonnes} tonnes of goods, to be lifted on {d1}."),
            V("{name} {g_bol}, {freight} का भाड़ा बताया गया था, वही रहेगा?",
              "{name} {g_bol}, {freight} ka bhaada bataaya gaya tha, wahi rahega?",
              "This is {name}; a freight of {freight} was quoted — will that hold?"),
        ),
        L(
            V("{tonnes} टन {crop} है, {village} से {city} तक जाना है।",
              "{tonnes} tan {crop} hai, {village} se {city} tak jaana hai.",
              "It is {tonnes} tonnes of {crop}, going from {village} to {city}."),
            V("भाड़ा {freight} तय हुआ था, {advance} अभी दे {g_dunga}।",
              "Bhaada {freight} tay hua tha, {advance} abhi de {g_dunga}.",
              "The freight settled was {freight}, and I will pay {advance} now."),
        ),
        L(
            V("{d1} को {time} तक गाड़ी {village} पहुँच जानी चाहिए।",
              "{d1} ko {time} tak gaadi {village} pahunch jaani chaahiye.",
              "The vehicle should reach {village} by {time} on {d1}."),
            V("लदान में दो घंटे लगेंगे, आदमी हमारे अपने रहेंगे।",
              "Ladaan mein do ghante lagenge, aadmi hamaare apne rahenge.",
              "Loading will take two hours, and the men will be our own."),
        ),
        OPT(
            V("{shop} को {d2} तक माल पहुँचाना है, देर नहीं होनी चाहिए।",
              "{shop} ko {d2} tak maal pahunchaana hai, der nahin honi chaahiye.",
              "The goods must reach {shop} by {d2}; there must be no delay."),
            V("{other} के रास्ते जाएँगे तो रास्ता छोटा पड़ेगा।",
              "{other} ke raaste jaayenge to raasta chhota padega.",
              "Going via {other} will make the route shorter."),
        ),
        L(
            V("माल {tonnes} टन से ज़्यादा नहीं होगा, यह पक्का है।",
              "Maal {tonnes} tan se zyaada nahin hoga, yah pakka hai.",
              "The goods will not exceed {tonnes} tonnes; that is certain."),
            V("न रास्ते में कहीं रुकना है, न कोई और माल चढ़ाना है।",
              "Na raaste mein kahin rukna hai, na koi aur maal chadhaana hai.",
              "There is no stopping on the way, and no other goods to be loaded."),
        ),
        OPT(
            V("गाड़ी का नंबर {reg} पहले से बता दीजिए, गेट पर दर्ज करवाना होता है।",
              "Gaadi ka number {reg} pehle se bata dijiye, gate par darj karvaana hota hai.",
              "Give me the vehicle number {reg} in advance; it has to be entered at the gate."),
            V("चालक का नाम भी {phone} पर भिजवा दीजिए।",
              "Chaalak ka naam bhi {phone} par bhijva dijiye.",
              "Please send the driver's name to {phone} as well."),
        ),
        OPT(
            V("तिरपाल गाड़ी में ही होना चाहिए, {crop} भीगना नहीं चाहिए।",
              "Tirpaal gaadi mein hi hona chaahiye, {crop} bheegna nahin chaahiye.",
              "The tarpaulin must be on the vehicle; the {crop} must not get wet."),
            V("पिछली बार बारिश में कुछ बोरे ख़राब हो गए थे।",
              "Pichhli baar baarish mein kuch bore kharaab ho gaye the.",
              "Last time some sacks were spoiled in the rain."),
        ),
        OPT(
            V("{freight} में तोल और पर्ची, दोनों शामिल रहेंगे न?",
              "{freight} mein tol aur parchi, donon shaamil rahenge na?",
              "Will both the weighing and the slip be included in {freight}?"),
            V("रास्ते का ख़र्च आपका रहेगा, यही बात हुई थी।",
              "Raaste ka kharch aapka rahega, yahi baat hui thi.",
              "The expenses on the way will be yours; that was what was agreed."),
        ),
        L(
            V("अगर {days} दिन में माल नहीं पहुँचा, तो सौदा टूट जाएगा।",
              "Agar {days} din mein maal nahin pahuncha, to sauda toot jaayega.",
              "If the goods do not arrive within {days} days, the deal will fall through."),
            V("अगर {freight} से भाड़ा बढ़ा, तो मुझे पहले बता दीजिए।",
              "Agar {freight} se bhaada badha, to mujhe pehle bata dijiye.",
              "If the freight goes above {freight}, tell me beforehand."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि गाड़ी कब चलेगी।",
              "Kripya {phone} par bata dijiye ki gaadi kab chalegi.",
              "Please tell me on {phone} when the vehicle will start."),
            V("{reg} रवाना होते ही {phone} पर ख़बर कर दीजिए।",
              "{reg} rawaana hote hi {phone} par khabar kar dijiye.",
              "As soon as {reg} sets off, let me know on {phone}."),
        ),
    ])


def b_cold(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 50)
    return dict(
        name=name, village=S.pick(rng, E.VILLAGE), city=S.pick(rng, E.CITY),
        crop=S.pick(rng, E.CROP),
        bags=small(rng.choice([80, 120, 180, 250])),
        rent=rupees(rng.choice([22, 28, 35, 42])),
        total=rupees(rng.choice([4800, 7200, 11000])),
        loss=rupees(rng.choice([9000, 15000, 24000])),
        slip=S.numeric_code(rng, 7, [3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.choice([3, 4, 5, 6])),
        days=small(rng.choice([5, 7, 10])), **g)


sc_cold = Scenario(
    "cold_storage", "Produce spoiled in a cold store",
    ["amounts", "numbers", "places", "digits", "negation", "condition"],
    b_cold,
    [
        L(
            V("{greet}, {name} {g_bol}, भंडारण को लेकर शिकायत है।",
              "{greet}, {name} {g_bol}, bhandaaran ko lekar shikaayat hai.",
              "{greet}, this is {name}; I have a complaint about storage."),
            V("{greet}, मैं {name} {g_bol} {village} से, पर्ची {slip} मेरी है।",
              "{greet}, main {name} {g_bol} {village} se, parchi {slip} meri hai.",
              "{greet}, this is {name} from {village}; slip {slip} is mine."),
            V("{d1} को {bags} बोरे {crop} रखवाए थे।",
              "{d1} ko {bags} bore {crop} rakhvaae the.",
              "On {d1} I put {bags} sacks of {crop} into storage."),
            V("{name} {g_bol}, निकालने पर आधा माल ख़राब निकला।",
              "{name} {g_bol}, nikaalne par aadha maal kharaab nikla.",
              "This is {name}; when it was taken out, half the goods were spoiled."),
        ),
        L(
            V("पर्ची संख्या {slip} है और {bags} बोरे दर्ज हैं।",
              "Parchi sankhya {slip} hai aur {bags} bore darj hain.",
              "The slip number is {slip} and {bags} sacks are recorded."),
            V("किराया {rent} प्रति बोरा था, कुल {total} बने थे।",
              "Kiraaya {rent} prati bora tha, kul {total} bane the.",
              "The rent was {rent} a sack, coming to {total} in all."),
        ),
        L(
            V("{months} महीने रखने के बाद भी माल ऐसा नहीं होना चाहिए था।",
              "{months} mahine rakhne ke baad bhi maal aisa nahin hona chaahiye tha.",
              "Even after {months} months in store the goods should not have been like this."),
            V("क़रीब {loss} का नुक़सान हो चुका है, यह मेरा अंदाज़ा है।",
              "Kareeb {loss} ka nuksaan ho chuka hai, yah mera andaaza hai.",
              "A loss of about {loss} has already been suffered, by my estimate."),
        ),
        OPT(
            V("{city} की मंडी में {d2} को बेचना था, अब कौन लेगा।",
              "{city} ki mandi mein {d2} ko bechna tha, ab kaun lega.",
              "It was to be sold in the {city} market on {d2}; who will take it now."),
            V("इसी फ़सल पर पूरे साल का हिसाब टिका था।",
              "Isi fasal par poore saal ka hisaab tika tha.",
              "The whole year's accounting rested on this crop."),
        ),
        L(
            V("माल रखते समय पूरी तरह सूखा था, कोई नमी नहीं थी।",
              "Maal rakhte samay poori tarah sookha tha, koi nami nahin thi.",
              "The goods were completely dry when stored; there was no moisture."),
            V("न बोरे फटे थे, न किसी ने छाँटने में कोई कमी रखी।",
              "Na bore phate the, na kisi ne chhaantne mein koi kami rakhi.",
              "The sacks were not torn, and nobody was careless in the sorting."),
        ),
        OPT(
            V("सुना है {months} महीने में दो बार बिजली लंबे समय तक गई थी।",
              "Suna hai {months} mahine mein do baar bijli lambe samay tak gayi thi.",
              "I hear the power was off for long stretches twice in those {months} months."),
            V("अगर ऐसा हुआ है, तो हमें बताया जाना चाहिए था।",
              "Agar aisa hua hai, to hamein bataaya jaana chaahiye tha.",
              "If that happened, we should have been told."),
        ),
        OPT(
            V("{village} के और किसानों का माल भी ऐसा ही निकला है।",
              "{village} ke aur kisaanon ka maal bhi aisa hi nikla hai.",
              "Other farmers from {village} have had their goods come out the same way."),
            V("सब मिलकर आए थे, पर कोई सुनने को तैयार नहीं था।",
              "Sab milkar aaye the, par koi sunne ko taiyaar nahin tha.",
              "We all came together, but nobody was willing to listen."),
        ),
        OPT(
            V("{total} का किराया मैंने पूरा चुका दिया है।",
              "{total} ka kiraaya maine poora chuka diya hai.",
              "I have paid the rent of {total} in full."),
            V("किराया वापस नहीं चाहिए, पर {loss} की भरपाई होनी चाहिए।",
              "Kiraaya waapas nahin chaahiye, par {loss} ki bharpaai honi chaahiye.",
              "I do not want the rent back, but {loss} should be made good."),
        ),
        L(
            V("अगर {days} दिन में जवाब नहीं मिला, तो हम सब मिलकर शिकायत करेंगे।",
              "Agar {days} din mein jawaab nahin mila, to hum sab milkar shikaayat karenge.",
              "If no answer comes within {days} days, we will all complain together."),
            V("अगर {slip} पर जाँच हो जाए, तो सच सामने आ जाएगा।",
              "Agar {slip} par jaanch ho jaaye, to sach saamne aa jaayega.",
              "If an inquiry is held on {slip}, the truth will come out."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {slip} पर क्या कार्रवाई होगी।",
              "Kripya {phone} par bata dijiye ki {slip} par kya kaarvaai hogi.",
              "Please tell me on {phone} what action will be taken on {slip}."),
            V("जाँच की तारीख़ तय हो तो {phone} पर ख़बर कर दीजिए।",
              "Jaanch ki taareekh tay ho to {phone} par khabar kar dijiye.",
              "If a date for the inquiry is fixed, let me know on {phone}."),
        ),
    ])


def b_supply(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), company=S.pick(rng, E.COMPANY),
        city=S.pick(rng, E.CITY), appliance=S.pick(rng, E.APPLIANCE),
        pieces=small(rng.choice([40, 60, 85, 120])),
        rate=rupees(rng.choice([840, 1150, 1600, 2200])),
        total=rupees(rng.choice([48000, 72000, 96000])),
        short=small(rng.choice([6, 9, 14])),
        inv=S.alpha_code(rng, 2, 6, [2, 3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([3, 5, 7, 10])), **g)


sc_supply = Scenario(
    "bulk_supply", "A wholesale consignment delivered short",
    ["organisations", "amounts", "numbers", "digits", "negation", "self-correction"],
    b_supply,
    [
        L(
            V("{greet}, {name} {g_bol}, एक सप्लाई में कमी निकली है।",
              "{greet}, {name} {g_bol}, ek supply mein kami nikli hai.",
              "{greet}, this is {name}; a consignment has come up short."),
            V("{greet}, मैं {name} {g_bol} {shop} से, बिल {inv} के बारे में।",
              "{greet}, main {name} {g_bol} {shop} se, bill {inv} ke baare mein.",
              "{greet}, this is {name} from {shop}, about invoice {inv}."),
            V("{d1} को {pieces} नग का ऑर्डर भेजा गया था।",
              "{d1} ko {pieces} nag ka order bheja gaya tha.",
              "An order of {pieces} pieces was sent on {d1}."),
            V("{name} {g_bol}, गिनती में {short} नग कम निकले हैं।",
              "{name} {g_bol}, ginti mein {short} nag kam nikle hain.",
              "This is {name}; on counting, {short} pieces are missing."),
        ),
        L(
            V("बिल संख्या {inv} है और उसमें {pieces} नग लिखे हैं।",
              "Bill sankhya {inv} hai aur usmein {pieces} nag likhe hain.",
              "The invoice number is {inv} and it shows {pieces} pieces."),
            V("भाव {rate} प्रति नग था, कुल {total} का बिल बना है।",
              "Bhaav {rate} prati nag tha, kul {total} ka bill bana hai.",
              "The rate was {rate} a piece, and the invoice comes to {total}."),
        ),
        L(
            V("{appliance} के {short} नग कम हैं, बाक़ी सब ठीक है।",
              "{appliance} ke {short} nag kam hain, baaki sab theek hai.",
              "{short} pieces of the {appliance} are missing; everything else is fine."),
            V("{short} कम थे, नहीं, सॉरी, दो और टूटे हुए भी निकले।",
              "{short} kam the, nahin, sorry, do aur toote hue bhi nikle.",
              "{short} were short — no, sorry, two more came out broken as well."),
        ),
        OPT(
            V("{company} को {d2} तक माल देना है, वहाँ देर नहीं कर {g_sakta}।",
              "{company} ko {d2} tak maal dena hai, wahaan der nahin kar {g_sakta}.",
              "The goods have to reach {company} by {d2}, and I cannot be late there."),
            V("पूरा ऑर्डर उसी के भरोसे लिया था।",
              "Poora order usi ke bharose liya tha.",
              "I took the whole order counting on that."),
        ),
        L(
            V("डिब्बे मेरे सामने ही खोले गए, किसी ने कुछ निकाला नहीं।",
              "Dibbe mere saamne hi khole gaye, kisi ne kuch nikaala nahin.",
              "The cartons were opened in front of me; nobody took anything out."),
            V("{inv} पर जो गिनती लिखी है, वह मिली नहीं है।",
              "{inv} par jo ginti likhi hai, wah mili nahin hai.",
              "The count written on {inv} is not what was received."),
        ),
        OPT(
            V("ढुलाई वाले कहते हैं कि उन्हें सीलबंद मिला था।",
              "Dhulaai waale kehte hain ki unhen seelband mila tha.",
              "The transporters say it came to them sealed."),
            V("तो कमी गोदाम में ही रह गई होगी।",
              "To kami godaam mein hi reh gayi hogi.",
              "So the shortfall must have stayed back at the warehouse."),
        ),
        OPT(
            V("{city} में इस माल की माँग अभी ज़्यादा है।",
              "{city} mein is maal ki maang abhi zyaada hai.",
              "Demand for these goods is high in {city} just now."),
            V("{short} नग के बिना ऑर्डर अधूरा रह जाएगा।",
              "{short} nag ke bina order adhoora reh jaayega.",
              "Without the {short} pieces the order will stay incomplete."),
        ),
        OPT(
            V("या तो {short} नग भिजवा दीजिए, या {total} में से काट दीजिए।",
              "Ya to {short} nag bhijva dijiye, ya {total} mein se kaat dijiye.",
              "Either send the {short} pieces, or deduct them from {total}."),
            V("मुझे दोनों में से कुछ भी मंज़ूर है, बस जल्दी हो।",
              "Mujhe donon mein se kuch bhi manzoor hai, bas jaldi ho.",
              "Either is acceptable to me, so long as it is quick."),
        ),
        L(
            V("अगर {days} दिन में हिसाब नहीं हुआ, तो अगला ऑर्डर नहीं दे {g_dunga}।",
              "Agar {days} din mein hisaab nahin hua, to agla order nahin de {g_dunga}.",
              "If this is not settled within {days} days, I will not place the next order."),
            V("अगर {short} नग आज चल पड़ें, तो {d2} तक पहुँच जाएँगे।",
              "Agar {short} nag aaj chal paden, to {d2} tak pahunch jaayenge.",
              "If the {short} pieces leave today, they will arrive by {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {inv} पर क्या करेंगे।",
              "Kripya {phone} par bata dijiye ki {inv} par kya karenge.",
              "Please tell me on {phone} what you will do about {inv}."),
            V("माल रवाना करते ही {phone} पर ख़बर कर दीजिए।",
              "Maal rawaana karte hi {phone} par khabar kar dijiye.",
              "As soon as the goods are despatched, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_movers, sc_truck, sc_cold, sc_supply]
