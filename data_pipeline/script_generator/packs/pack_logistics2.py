# Moving goods, second set: courier booking, freight claims, warehouse, returns.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_courier_book(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 15)
    return dict(
        name=name, courier=S.pick(rng, E.COURIER), city=S.pick(rng, E.CITY),
        other=S.pick(rng, E.CITY), receiver=S.person(rng),
        weight=small(rng.choice([2, 5, 9, 14])),
        charge=rupees(rng.choice([250, 450, 800, 1300])),
        value=rupees(rng.choice([6000, 12000, 20000])),
        ref=S.alpha_code(rng, 2, 8, [2, 4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([11, 12, 1]), rng.choice([0, 30]), "dopahar"),
        days=small(rng.choice([2, 3, 5])), **g)


sc_courier_book = Scenario(
    "courier_booking", "Booking a parcel pickup and settling what it costs",
    ["places", "amounts", "numbers", "times", "negation", "condition"],
    b_courier_book,
    [
        L(
            V("{greet}, {name} {g_bol}, एक पार्सल भिजवाना है।",
              "{greet}, {name} {g_bol}, ek parcel bhijvaana hai.",
              "{greet}, this is {name}; I need to send a parcel."),
            V("{greet}, मैं {name} {g_bol} {city} से, {other} भेजना है।",
              "{greet}, main {name} {g_bol} {city} se, {other} bhejna hai.",
              "{greet}, this is {name} from {city}; it has to go to {other}."),
            V("वज़न क़रीब {weight} किलो है, {d1} को उठवाना है।",
              "Wazan kareeb {weight} kilo hai, {d1} ko uthvaana hai.",
              "The weight is about {weight} kilos, to be picked up on {d1}."),
            V("{name} {g_bol}, {charge} का भाव सुना है, यही रहेगा?",
              "{name} {g_bol}, {charge} ka bhaav suna hai, yahi rahega?",
              "This is {name}; I hear the charge is {charge} — will that hold?"),
        ),
        L(
            V("{weight} किलो का पार्सल है, {city} से {other} तक।",
              "{weight} kilo ka parcel hai, {city} se {other} tak.",
              "It is a {weight} kilo parcel, from {city} to {other}."),
            V("{receiver} के पते पर पहुँचाना है, नंबर भी दे {g_dunga}।",
              "{receiver} ke pate par pahunchaana hai, number bhi de {g_dunga}.",
              "It has to reach {receiver}'s address, and I will give the number too."),
        ),
        L(
            V("{d1} को {time} तक आदमी भेज दीजिए, मैं घर पर रहूँगा।",
              "{d1} ko {time} tak aadmi bhej dijiye, main ghar par rahoonga.",
              "Send a man by {time} on {d1}; I will be at home."),
            V("सामान की क़ीमत {value} है, बीमा करवाना चाहिए क्या?",
              "Saamaan ki keemat {value} hai, beema karvaana chaahiye kya?",
              "The goods are worth {value}; should they be insured?"),
        ),
        OPT(
            V("{d2} तक पहुँच जाना चाहिए, वहाँ ज़रूरत है।",
              "{d2} tak pahunch jaana chaahiye, wahaan zaroorat hai.",
              "It should arrive by {d2}; it is needed there."),
            V("देर हुई तो भेजने का कोई मतलब नहीं रहेगा।",
              "Der hui to bhejne ka koi matlab nahin rahega.",
              "If it is late, there will be no point in sending it."),
        ),
        L(
            V("सामान में कुछ भी नाज़ुक नहीं है, न कोई तरल चीज़।",
              "Saamaan mein kuch bhi naazuk nahin hai, na koi taral cheez.",
              "There is nothing fragile in it, and no liquid."),
            V("{weight} किलो से ज़्यादा भी नहीं होगा, तोल लीजिएगा।",
              "{weight} kilo se zyaada bhi nahin hoga, tol lijiyega.",
              "It will not exceed {weight} kilos; you may weigh it."),
        ),
        OPT(
            V("डिब्बा मैं ख़ुद पैक कर {g_dunga}, मज़बूत रहेगा।",
              "Dibba main khud pack kar {g_dunga}, mazboot rahega.",
              "I will pack the box myself, and it will be sturdy."),
            V("अगर आपका डिब्बा चाहिए, तो वह भी बता दीजिए।",
              "Agar aapka dibba chaahiye, to wah bhi bata dijiye.",
              "If your own box is required, do tell me."),
        ),
        OPT(
            V("{courier} से पहले भी भेज {g_chuka} हूँ।",
              "{courier} se pehle bhi bhej {g_chuka} hoon.",
              "I have sent things through {courier} before."),
            V("तब सब ठीक पहुँचा था, इसीलिए फिर फ़ोन किया।",
              "Tab sab theek pahuncha tha, isiliye phir phone kiya.",
              "Everything arrived fine then, which is why I rang again."),
        ),
        OPT(
            V("{charge} में उठाना और पहुँचाना, दोनों शामिल हैं न?",
              "{charge} mein uthaana aur pahunchaana, donon shaamil hain na?",
              "Does {charge} include both pickup and delivery?"),
            V("बाद में अलग से कुछ न लगे, यही पूछ {g_raha} हूँ।",
              "Baad mein alag se kuch na lage, yahi poochh {g_raha} hoon.",
              "I am asking so nothing extra comes up later."),
        ),
        L(
            V("अगर {days} दिन में नहीं पहुँचा, तो भेजने का फ़ायदा नहीं।",
              "Agar {days} din mein nahin pahuncha, to bhejne ka faayda nahin.",
              "If it does not arrive within {days} days, there is no point sending it."),
            V("अगर {charge} पर तय हो जाए, तो मैं {d1} को तैयार रखूँगा।",
              "Agar {charge} par tay ho jaaye, to main {d1} ko taiyaar rakhoonga.",
              "If it is settled at {charge}, I will have it ready on {d1}."),
        ),
        L(
            V("कृपया {phone} पर बुकिंग संख्या {ref} भिजवा दीजिए।",
              "Kripya {phone} par booking sankhya {ref} bhijva dijiye.",
              "Please have the booking number {ref} sent to {phone}."),
            V("आदमी चलते ही {phone} पर कॉल कर दीजिए।",
              "Aadmi chalte hi {phone} par call kar dijiye.",
              "As soon as the man sets off, call me on {phone}."),
        ),
    ])


def b_freightclaim(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), shop=S.pick(rng, E.SHOP),
        city=S.pick(rng, E.CITY), other=S.pick(rng, E.CITY),
        value=rupees(rng.choice([28000, 45000, 72000, 110000])),
        offered=rupees(rng.choice([6000, 12000, 20000])),
        boxes=small(rng.choice([8, 14, 22, 30])),
        damaged=small(rng.choice([3, 5, 9])),
        lr=S.alpha_code(rng, 2, 8, [2, 4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([7, 10, 15])), **g)


sc_freightclaim = Scenario(
    "freight_damage", "A consignment damaged in transit and undercompensated",
    ["amounts", "numbers", "places", "digits", "negation", "self-correction"],
    b_freightclaim,
    [
        L(
            V("{greet}, {name} {g_bol}, माल रास्ते में ख़राब हो गया है।",
              "{greet}, {name} {g_bol}, maal raaste mein kharaab ho gaya hai.",
              "{greet}, this is {name}; goods have been damaged in transit."),
            V("{greet}, मैं {name} {g_bol} {shop} से, बिल्टी {lr} है।",
              "{greet}, main {name} {g_bol} {shop} se, bilty {lr} hai.",
              "{greet}, this is {name} from {shop}; the consignment note is {lr}."),
            V("{d1} को {other} से {city} माल आया था।",
              "{d1} ko {other} se {city} maal aaya tha.",
              "The goods came from {other} to {city} on {d1}."),
            V("{name} {g_bol}, {boxes} में से {damaged} डिब्बे टूटे निकले।",
              "{name} {g_bol}, {boxes} mein se {damaged} dibbe toote nikle.",
              "This is {name}; {damaged} of the {boxes} cartons came out broken."),
        ),
        L(
            V("बिल्टी संख्या {lr} है और {boxes} डिब्बे भेजे थे।",
              "Bilty sankhya {lr} hai aur {boxes} dibbe bheje the.",
              "The consignment note is {lr} and {boxes} cartons were sent."),
            V("ख़राब माल की क़ीमत क़रीब {value} बैठती है।",
              "Kharaab maal ki keemat kareeb {value} baithti hai.",
              "The damaged goods come to about {value}."),
        ),
        L(
            V("अब सिर्फ़ {offered} देने की बात हो रही है।",
              "Ab sirf {offered} dene ki baat ho rahi hai.",
              "Now there is talk of paying only {offered}."),
            V("{offered} कहा, नहीं, सॉरी, उससे भी कुछ कम बताया गया था।",
              "{offered} kaha, nahin, sorry, usse bhi kuch kam bataaya gaya tha.",
              "{offered} was said — no, sorry, even less than that had been quoted."),
        ),
        OPT(
            V("उतारते समय ही फ़ोटो खींच ली थीं।",
              "Utaarte samay hi photo kheench li theen.",
              "Photographs were taken at the time of unloading."),
            V("चालक ने भी काग़ज़ पर दस्तख़त कर दिए थे।",
              "Chaalak ne bhi kaagaz par dastakhat kar diye the.",
              "The driver also signed the paper."),
        ),
        L(
            V("डिब्बे ठीक से पैक किए थी, कोई कमी नहीं थी।",
              "Dibbe theek se pack kiye the, koi kami nahin thi.",
              "The cartons were properly packed; there was nothing lacking."),
            V("न वज़न ज़्यादा था, न कोई मना चीज़ थी।",
              "Na wazan zyaada tha, na koi mana cheez thi.",
              "The weight was not excessive, and there was nothing prohibited."),
        ),
        OPT(
            V("{company} को {d2} तक माल देना था।",
              "{company} ko {d2} tak maal dena tha.",
              "The goods were to go to {company} by {d2}."),
            V("अब वह ऑर्डर भी हाथ से निकल जाएगा।",
              "Ab wah order bhi haath se nikal jaayega.",
              "Now that order will be lost as well."),
        ),
        OPT(
            V("{lr} पर बीमे की बात भी लिखी थी।",
              "{lr} par beeme ki baat bhi likhi thi.",
              "Insurance was also mentioned on {lr}."),
            V("उसका प्रीमियम मैंने अलग से भरा था।",
              "Uska premium maine alag se bhara tha.",
              "I paid that premium separately."),
        ),
        OPT(
            V("{value} की भरपाई नहीं तो कम से कम आधी हो।",
              "{value} ki bharpaai nahin to kam se kam aadhi ho.",
              "If not the full {value}, at least half should be made good."),
            V("{offered} में तो ढुलाई का ख़र्च भी नहीं निकलता।",
              "{offered} mein to dhulaai ka kharch bhi nahin nikalta.",
              "{offered} does not even cover the freight."),
        ),
        L(
            V("अगर {days} दिन में फ़ैसला नहीं हुआ, तो मैं क़ानूनी रास्ता लूँगा।",
              "Agar {days} din mein faisla nahin hua, to main kaanooni raasta loonga.",
              "If no decision comes within {days} days, I will take legal advice."),
            V("अगर {value} के हिसाब से बन जाए, तो आगे भी काम करते रहेंगे।",
              "Agar {value} ke hisaab se ban jaaye, to aage bhi kaam karte rahenge.",
              "If it is worked out against {value}, we will go on doing business."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {lr} पर क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki {lr} par kya tay hua.",
              "Please tell me on {phone} what has been settled on {lr}."),
            V("फ़ैसला होते ही {phone} पर ख़बर कर दीजिए।",
              "Faisla hote hi {phone} par khabar kar dijiye.",
              "As soon as a decision is made, let me know on {phone}."),
        ),
    ])


def b_warehouse(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 40)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), city=S.pick(rng, E.CITY),
        company=S.pick(rng, E.COMPANY),
        rent=rupees(rng.choice([12000, 18000, 28000, 40000])),
        deposit=rupees(rng.choice([36000, 54000, 84000])),
        sqft=small(rng.choice([400, 700, 1200, 2000])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.choice([6, 11, 24])),
        days=small(rng.choice([7, 10, 15])), **g)


sc_warehouse = Scenario(
    "warehouse_rent", "Taking a godown on rent and fixing the terms",
    ["places", "amounts", "numbers", "organisations", "negation", "condition"],
    b_warehouse,
    [
        L(
            V("{greet}, {name} {g_bol}, एक गोदाम किराए पर चाहिए।",
              "{greet}, {name} {g_bol}, ek godaam kiraaye par chaahiye.",
              "{greet}, this is {name}; I need a godown on rent."),
            V("{greet}, मैं {name} {g_bol} {shop} से, {city} में जगह चाहिए।",
              "{greet}, main {name} {g_bol} {shop} se, {city} mein jagah chaahiye.",
              "{greet}, this is {name} from {shop}; I need space in {city}."),
            V("क़रीब {sqft} वर्ग फ़ुट की ज़रूरत है।",
              "Kareeb {sqft} varg foot ki zaroorat hai.",
              "About {sqft} square feet is needed."),
            V("{name} {g_bol}, {d1} से लेना {g_chahta}।",
              "{name} {g_bol}, {d1} se lena {g_chahta}.",
              "This is {name}; I want it from {d1}."),
        ),
        L(
            V("{sqft} वर्ग फ़ुट चाहिए, {d1} से {months} महीने के लिए।",
              "{sqft} varg foot chaahiye, {d1} se {months} mahine ke liye.",
              "I need {sqft} square feet, for {months} months from {d1}."),
            V("किराया {rent} महीना सुना है, यही सही है?",
              "Kiraaya {rent} maheena suna hai, yahi sahi hai?",
              "I hear the rent is {rent} a month; is that right?"),
        ),
        L(
            V("{company} का माल रखना है, सूखा सामान ही रहेगा।",
              "{company} ka maal rakhna hai, sookha saamaan hi rahega.",
              "{company}'s goods are to be stored; it will be dry goods only."),
            V("कोई ज्वलनशील चीज़ नहीं रखनी, यह मैं लिखकर दे {g_dunga}।",
              "Koi jwalansheel cheez nahin rakhni, yah main likhkar de {g_dunga}.",
              "Nothing inflammable will be stored; I will give that in writing."),
        ),
        OPT(
            V("ट्रक अंदर तक आ सकता है या बाहर उतारना होगा?",
              "Truck andar tak aa sakta hai ya baahar utaarna hoga?",
              "Can a truck come right in, or will unloading be outside?"),
            V("रोज़ का आना-जाना रहेगा, यह पहले बता देना ठीक है।",
              "Roz ka aana-jaana rahega, yah pehle bata dena theek hai.",
              "There will be daily movement; better to say so in advance."),
        ),
        L(
            V("{deposit} जमानत देने को तैयार हूँ, यह सामान्य है।",
              "{deposit} zamaanat dene ko taiyaar hoon, yah saamaany hai.",
              "I am ready to pay {deposit} as deposit; that is normal."),
            V("न किराया रोकूँगा, न समय से ज़्यादा रुकूँगा।",
              "Na kiraaya rokoonga, na samay se zyaada rukoonga.",
              "I will neither withhold rent nor stay beyond the term."),
        ),
        OPT(
            V("बिजली और पानी का अलग मीटर है क्या?",
              "Bijli aur paani ka alag meter hai kya?",
              "Is there a separate meter for electricity and water?"),
            V("वह ख़र्च मैं अलग से उठा {g_lunga}।",
              "Wah kharch main alag se utha {g_lunga}.",
              "I will bear that cost separately."),
        ),
        OPT(
            V("छत से पानी तो नहीं टपकता, यह देख लेना चाहूँगा।",
              "Chhat se paani to nahin tapakta, yah dekh lena chaahoonga.",
              "I would like to check that the roof does not leak."),
            V("{d2} को एक बार आकर देख {g_sakta}।",
              "{d2} ko ek baar aakar dekh {g_sakta}.",
              "I can come and look once on {d2}."),
        ),
        OPT(
            V("करारनामा {months} महीने का बनवा लेंगे।",
              "Karaarnaama {months} mahine ka banva lenge.",
              "We will have the agreement made for {months} months."),
            V("आगे बढ़ाना हो तो पहले बता दूँगा।",
              "Aage badhaana ho to pehle bata doonga.",
              "If it is to be extended, I will say so in advance."),
        ),
        L(
            V("अगर {days} दिन में तय नहीं हुआ, तो मुझे कहीं और देखना पड़ेगा।",
              "Agar {days} din mein tay nahin hua, to mujhe kahin aur dekhna padega.",
              "If it is not settled within {days} days, I will have to look elsewhere."),
            V("अगर {rent} पर बात बन जाए, तो मैं {deposit} आज ही दे {g_dunga}।",
              "Agar {rent} par baat ban jaaye, to main {deposit} aaj hi de {g_dunga}.",
              "If it is agreed at {rent}, I will pay {deposit} today itself."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki {ref} par kya tay hua.",
              "Please tell me on {phone} what has been settled on {ref}."),
            V("तय होते ही {phone} पर ख़बर कर दीजिए।",
              "Tay hote hi {phone} par khabar kar dijiye.",
              "As soon as it is settled, let me know on {phone}."),
        ),
    ])


def b_return_pickup(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, courier=S.pick(rng, E.COURIER), shop=S.pick(rng, E.SHOP),
        apartment=S.pick(rng, E.APARTMENT), appliance=S.pick(rng, E.APPLIANCE),
        price=rupees(rng.choice([3200, 5800, 9500, 15000])),
        ref=S.alpha_code(rng, 2, 8, [2, 4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([10, 11, 12]), rng.choice([0, 30]), "subah"),
        tries=small(rng.choice([2, 3, 4])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_return_pickup = Scenario(
    "return_pickup2", "A return pickup that is marked failed without anyone coming",
    ["organisations", "amounts", "times", "digits", "negation", "condition"],
    b_return_pickup,
    [
        L(
            V("{greet}, {name} {g_bol}, वापसी का सामान कोई लेने नहीं आया।",
              "{greet}, {name} {g_bol}, waapsi ka saamaan koi lene nahin aaya.",
              "{greet}, this is {name}; nobody has come to collect a return."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, वापसी {ref} है।",
              "{greet}, main {name} {g_bol} {apartment} se, waapsi {ref} hai.",
              "{greet}, this is {name} from {apartment}; the return is {ref}."),
            V("{d1} को उठाना था, {tries} बार तारीख़ निकल गई।",
              "{d1} ko uthaana tha, {tries} baar taareekh nikal gayi.",
              "It was to be picked up on {d1}, and the date has passed {tries} times."),
            V("{name} {g_bol}, ऐप पर असफल दिखा दिया जाता है।",
              "{name} {g_bol}, app par asaphal dikha diya jaata hai.",
              "This is {name}; it is marked as failed on the app."),
        ),
        L(
            V("वापसी संख्या {ref} है और {appliance} लौटाना है।",
              "Waapsi sankhya {ref} hai aur {appliance} lautaana hai.",
              "The return number is {ref} and the {appliance} is to go back."),
            V("{price} का भुगतान हो चुका है, वही वापस आना है।",
              "{price} ka bhugtaan ho chuka hai, wahi waapas aana hai.",
              "{price} has been paid, and that is what should come back."),
        ),
        L(
            V("{time} तक रोज़ घर पर {g_rehta} हूँ, कोई नहीं आता।",
              "{time} tak roz ghar par {g_rehta} hoon, koi nahin aata.",
              "I stay at home until {time} every day, and nobody comes."),
            V("फ़ोन भी बंद नहीं था, न कोई कॉल आई।",
              "Phone bhi band nahin tha, na koi call aayi.",
              "The phone was not off, and no call came."),
        ),
        OPT(
            V("{apartment} के गेट पर नाम और नंबर दोनों लिखे हैं।",
              "{apartment} ke gate par naam aur number donon likhe hain.",
              "Both the name and number are written at the gate of {apartment}."),
            V("ढूँढने में कोई दिक़्क़त नहीं होनी चाहिए।",
              "Dhoondhne mein koi dikkat nahin honi chaahiye.",
              "There should be no difficulty finding it."),
        ),
        L(
            V("डिब्बा वैसा ही रखा है, न खोला, न इस्तेमाल किया।",
              "Dibba waisa hi rakha hai, na khola, na istemaal kiya.",
              "The box is as it was; it was neither opened nor used."),
            V("{ref} पर वापसी समय के अंदर ही माँगी थी।",
              "{ref} par waapsi samay ke andar hi maangi thi.",
              "The return on {ref} was asked for within the time allowed."),
        ),
        OPT(
            V("{courier} के नंबर पर फ़ोन किया, कोई नहीं उठाता।",
              "{courier} ke number par phone kiya, koi nahin uthaata.",
              "I rang the {courier} number and nobody picks up."),
            V("{shop} के ऐप पर भी शिकायत डाल {g_chuka} हूँ।",
              "{shop} ke app par bhi shikaayat daal {g_chuka} hoon.",
              "I have also put a complaint on the {shop} app."),
        ),
        OPT(
            V("हर बार वापसी की अवधि कम होती जा रही है।",
              "Har baar waapsi ki avadhi kam hoti ja rahi hai.",
              "Each time the return window keeps shrinking."),
            V("{d2} के बाद शायद वापसी ही बंद हो जाए।",
              "{d2} ke baad shaayad waapsi hi band ho jaaye.",
              "After {d2} the return may close altogether."),
        ),
        OPT(
            V("अगर मुझे ख़ुद जाकर देना हो, तो पता बता दीजिए।",
              "Agar mujhe khud jaakar dena ho, to pata bata dijiye.",
              "If I have to deliver it myself, give me the address."),
            V("मैं {d2} तक छोड़ आ {g_jaunga}।",
              "Main {d2} tak chhod aa {g_jaunga}.",
              "I will drop it off by {d2}."),
        ),
        L(
            V("अगर {days} दिन में कोई नहीं आया, तो मैं शिकायत बढ़ा {g_dunga}।",
              "Agar {days} din mein koi nahin aaya, to main shikaayat badha {g_dunga}.",
              "If nobody comes within {days} days, I will escalate the complaint."),
            V("अगर {time} तक कोई आ जाए, तो सामान तैयार मिलेगा।",
              "Agar {time} tak koi aa jaaye, to saamaan taiyaar milega.",
              "If somebody comes by {time}, the goods will be ready."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर कब आएँगे।",
              "Kripya {phone} par bata dijiye ki {ref} par kab aayenge.",
              "Please tell me on {phone} when you will come for {ref}."),
            V("आदमी चलते ही {phone} पर कॉल कर दीजिए।",
              "Aadmi chalte hi {phone} par call kar dijiye.",
              "As soon as the man sets off, call me on {phone}."),
        ),
    ])


SCENARIOS = [sc_courier_book, sc_freightclaim, sc_warehouse, sc_return_pickup]
