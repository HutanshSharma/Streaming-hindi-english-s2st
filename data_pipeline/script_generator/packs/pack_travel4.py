# Travel, fourth set: bus passes, airport transfers, baggage, hotel disputes.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_buspass(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 28)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        school=S.pick(rng, E.SCHOOL), child=S.person(rng),
        monthly=rupees(rng.choice([450, 700, 950, 1300])),
        fine=rupees(rng.choice([200, 350, 500])),
        pass_no=S.numeric_code(rng, 7, [3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.choice([3, 6, 12])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_buspass = Scenario(
    "bus_pass", "A student bus pass rejected by the conductor",
    ["places", "amounts", "numbers", "digits", "negation", "condition"],
    b_buspass,
    [
        L(
            V("{greet}, {name} {g_bol}, बस पास को लेकर शिकायत है।",
              "{greet}, {name} {g_bol}, bus pass ko lekar shikaayat hai.",
              "{greet}, this is {name}; I have a complaint about a bus pass."),
            V("{greet}, मैं {name} {g_bol} {locality} से, पास {pass_no} है।",
              "{greet}, main {name} {g_bol} {locality} se, pass {pass_no} hai.",
              "{greet}, this is {name} from {locality}; the pass is {pass_no}."),
            V("{d1} को {child} से कंडक्टर ने किराया माँग लिया था।",
              "{d1} ko {child} se conductor ne kiraaya maang liya tha.",
              "On {d1} the conductor demanded a fare from {child}."),
            V("{name} {g_bol}, पास {months} महीने का बना हुआ है।",
              "{name} {g_bol}, pass {months} mahine ka bana hua hai.",
              "This is {name}; the pass is made out for {months} months."),
        ),
        L(
            V("पास संख्या {pass_no} है और {months} महीने की अवधि है।",
              "Pass sankhya {pass_no} hai aur {months} mahine ki avadhi hai.",
              "The pass number is {pass_no} and the period is {months} months."),
            V("महीने का {monthly} भरा था, रसीद मेरे पास है।",
              "Maheene ka {monthly} bhara tha, raseed mere paas hai.",
              "I paid {monthly} a month, and I have the receipt."),
        ),
        L(
            V("{child} {school} जाने के लिए रोज़ यही बस लेती है।",
              "{child} {school} jaane ke liye roz yahi bus leti hai.",
              "{child} takes this same bus to {school} every day."),
            V("उस दिन {fine} जुर्माना भी भरना पड़ा था।",
              "Us din {fine} jurmaana bhi bharna pada tha.",
              "That day a fine of {fine} had to be paid as well."),
        ),
        OPT(
            V("कंडक्टर ने कहा कि पास इस रास्ते का नहीं है।",
              "Conductor ne kaha ki pass is raaste ka nahin hai.",
              "The conductor said the pass is not for this route."),
            V("पर पास बनवाते समय यही रास्ता लिखवाया था।",
              "Par pass banvaate samay yahi raasta likhvaaya tha.",
              "But this is the very route written when the pass was made."),
        ),
        L(
            V("{pass_no} पर कोई काट-छाँट नहीं है, न तारीख़ निकली है।",
              "{pass_no} par koi kaat-chhaant nahin hai, na taareekh nikli hai.",
              "There is no alteration on {pass_no}, and the date has not expired."),
            V("न {child} ने कभी बिना पास सफ़र किया।",
              "Na {child} ne kabhi bina pass safar kiya.",
              "{child} has never travelled without the pass either."),
        ),
        OPT(
            V("{locality} से {school} तक का ही रास्ता है।",
              "{locality} se {school} tak ka hi raasta hai.",
              "The route is only from {locality} to {school}."),
            V("बीच में कहीं उतरना-चढ़ना नहीं होता।",
              "Beech mein kahin utarna-chadhna nahin hota.",
              "There is no getting on or off anywhere in between."),
        ),
        OPT(
            V("{d2} को फिर वही कंडक्टर मिला था।",
              "{d2} ko phir wahi conductor mila tha.",
              "On {d2} the same conductor was there again."),
            V("बच्ची डरकर अब बस में बैठना नहीं चाहती।",
              "Bachchi darkar ab bus mein baithna nahin chaahti.",
              "The child is frightened and does not want to board the bus now."),
        ),
        OPT(
            V("{fine} वापस नहीं चाहिए, बस बात साफ़ हो जाए।",
              "{fine} waapas nahin chaahiye, bas baat saaf ho jaaye.",
              "I do not want {fine} back; the matter just needs clearing up."),
            V("अगर पास में कोई कमी है, तो नया बनवा {g_lunga}।",
              "Agar pass mein koi kami hai, to naya banva {g_lunga}.",
              "If there is anything lacking in the pass, I will have a new one made."),
        ),
        L(
            V("अगर {days} दिन में जवाब नहीं मिला, तो मैं दफ़्तर आ {g_jaunga}।",
              "Agar {days} din mein jawaab nahin mila, to main daftar aa {g_jaunga}.",
              "If no answer comes within {days} days, I will come to the office."),
            V("अगर {pass_no} सही है, तो कंडक्टर को बता दीजिए।",
              "Agar {pass_no} sahi hai, to conductor ko bata dijiye.",
              "If {pass_no} is valid, please tell the conductor so."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {pass_no} पर क्या नियम है।",
              "Kripya {phone} par bata dijiye ki {pass_no} par kya niyam hai.",
              "Please tell me on {phone} what the rule is on {pass_no}."),
            V("कुछ तय हो जाए तो {phone} पर ख़बर कर दीजिए।",
              "Kuch tay ho jaaye to {phone} par khabar kar dijiye.",
              "Once something is settled, let me know on {phone}."),
        ),
    ])


def b_airport(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY), reg=S.vehicle_reg(rng, st),
        quote=rupees(rng.choice([800, 1200, 1800, 2600])),
        asked=rupees(rng.choice([1500, 2200, 3200, 4200])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([4, 5, 6]), rng.choice([0, 15, 30]), "subah"),
        mins=small(rng.choice([20, 35, 50])),
        days=small(rng.choice([2, 3, 5])), **g)


sc_airport = Scenario(
    "airport_transfer", "A pre-booked airport cab arriving late and charging more",
    ["amounts", "times", "places", "digits", "negation", "self-correction"],
    b_airport,
    [
        L(
            V("{greet}, {name} {g_bol}, हवाई अड्डे की कैब को लेकर शिकायत है।",
              "{greet}, {name} {g_bol}, hawaai adde ki cab ko lekar shikaayat hai.",
              "{greet}, this is {name}; I have a complaint about an airport cab."),
            V("{greet}, मैं {name} {g_bol} {locality} से, बुकिंग {ref} है।",
              "{greet}, main {name} {g_bol} {locality} se, booking {ref} hai.",
              "{greet}, this is {name} from {locality}; the booking is {ref}."),
            V("{d1} को {time} की गाड़ी बुक की थी, {mins} मिनट देर से आई।",
              "{d1} ko {time} ki gaadi book ki thi, {mins} minute der se aayi.",
              "I booked a car for {time} on {d1}, and it came {mins} minutes late."),
            V("{name} {g_bol}, भाड़ा {quote} तय था, माँगे {asked} गए।",
              "{name} {g_bol}, bhaada {quote} tay tha, maange {asked} gaye.",
              "This is {name}; the fare settled was {quote}, and {asked} was demanded."),
        ),
        L(
            V("बुकिंग संख्या {ref} है और गाड़ी {reg} आई थी।",
              "Booking sankhya {ref} hai aur gaadi {reg} aayi thi.",
              "The booking number is {ref} and the vehicle {reg} came."),
            V("ऐप पर {quote} दिखा था, वही पक्का था।",
              "App par {quote} dikha tha, wahi pakka tha.",
              "The app showed {quote}, and that was confirmed."),
        ),
        L(
            V("{mins} मिनट देर से आने पर उड़ान छूटते-छूटते बची।",
              "{mins} minute der se aane par udaan chhootte-chhootte bachi.",
              "Coming {mins} minutes late, the flight was very nearly missed."),
            V("{asked} माँगे, नहीं, सॉरी, उससे भी कुछ ज़्यादा माँगे गए थे।",
              "{asked} maange, nahin, sorry, usse bhi kuch zyaada maange gaye the.",
              "{asked} was demanded — no, sorry, somewhat more than that."),
        ),
        OPT(
            V("{company} के काम से जाना था, देर होना ठीक नहीं था।",
              "{company} ke kaam se jaana tha, der hona theek nahin tha.",
              "I was travelling for {company}, and being late was not acceptable."),
            V("चालक ने रास्ता भी लंबा लिया था।",
              "Chaalak ne raasta bhi lamba liya tha.",
              "The driver also took a longer route."),
        ),
        L(
            V("मैंने न बुकिंग बदली, न कोई और जगह जोड़ी।",
              "Maine na booking badli, na koi aur jagah jodi.",
              "I did not change the booking, nor add any other stop."),
            V("{ref} पर {locality} से हवाई अड्डे तक ही लिखा था।",
              "{ref} par {locality} se hawaai adde tak hi likha tha.",
              "{ref} said only from {locality} to the airport."),
        ),
        OPT(
            V("टोल का पैसा मैंने अलग से दे दिया था।",
              "Toll ka paisa maine alag se de diya tha.",
              "I paid the toll separately myself."),
            V("फिर भी भाड़ा बढ़ाकर माँगा गया।",
              "Phir bhi bhaada badhaakar maanga gaya.",
              "And still an inflated fare was demanded."),
        ),
        OPT(
            V("{city} में सुबह इतनी भीड़ भी नहीं होती।",
              "{city} mein subah itni bheed bhi nahin hoti.",
              "There is not even much traffic in {city} that early."),
            V("{time} पर रास्ता लगभग ख़ाली रहता है।",
              "{time} par raasta lagbhag khaali rehta hai.",
              "At {time} the road is almost empty."),
        ),
        OPT(
            V("{quote} मैं ख़ुशी से दे {g_dunga}, वही तय था।",
              "{quote} main khushi se de {g_dunga}, wahi tay tha.",
              "I will gladly pay {quote}; that is what was agreed."),
            V("पर अंतर की रक़म वापस होनी चाहिए।",
              "Par antar ki rakam waapas honi chaahiye.",
              "But the difference should be refunded."),
        ),
        L(
            V("अगर {days} दिन में पैसा वापस नहीं हुआ, तो मैं शिकायत कर {g_dunga}।",
              "Agar {days} din mein paisa waapas nahin hua, to main shikaayat kar {g_dunga}.",
              "If the money is not refunded within {days} days, I will complain."),
            V("अगर {quote} पर हिसाब बन जाए, तो बात यहीं ख़त्म।",
              "Agar {quote} par hisaab ban jaaye, to baat yahin khatm.",
              "If the account is made at {quote}, the matter ends here."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या हुआ।",
              "Kripya {phone} par bata dijiye ki {ref} par kya hua.",
              "Please tell me on {phone} what has happened on {ref}."),
            V("पैसा लौटते ही {phone} पर ख़बर कर दीजिए।",
              "Paisa lautte hi {phone} par khabar kar dijiye.",
              "As soon as the money is returned, let me know on {phone}."),
        ),
    ])


def b_baggage(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 14)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), city=S.pick(rng, E.CITY),
        other=S.pick(rng, E.CITY), gadget=S.pick(rng, E.GADGET),
        value=rupees(rng.choice([14000, 24000, 38000, 55000])),
        offered=rupees(rng.choice([3000, 6000, 9000])),
        tag=S.alpha_code(rng, 2, 8, [2, 4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([2, 3, 5, 7])),
        weeks=small(rng.randrange(2, 6)), **g)


sc_baggage = Scenario(
    "damaged_baggage", "A suitcase returned broken with its contents damaged",
    ["organisations", "amounts", "places", "digits", "negation", "condition"],
    b_baggage,
    [
        L(
            V("{greet}, {name} {g_bol}, मेरा सामान टूटकर आया है।",
              "{greet}, {name} {g_bol}, mera saamaan tootkar aaya hai.",
              "{greet}, this is {name}; my luggage came back broken."),
            V("{greet}, मैं {name} {g_bol} {city} से, टैग {tag} है।",
              "{greet}, main {name} {g_bol} {city} se, tag {tag} hai.",
              "{greet}, this is {name} from {city}; the tag is {tag}."),
            V("{d1} को {other} से आया था, बैग टूटा हुआ मिला।",
              "{d1} ko {other} se aaya tha, bag toota hua mila.",
              "I travelled from {other} on {d1}, and the bag came broken."),
            V("{name} {g_bol}, अंदर रखा {gadget} भी ख़राब हो गया।",
              "{name} {g_bol}, andar rakha {gadget} bhi kharaab ho gaya.",
              "This is {name}; the {gadget} inside was damaged too."),
        ),
        L(
            V("टैग संख्या {tag} है और सामान {other} से आया था।",
              "Tag sankhya {tag} hai aur saamaan {other} se aaya tha.",
              "The tag number is {tag} and the baggage came from {other}."),
            V("{gadget} की क़ीमत {value} थी, बिल मेरे पास है।",
              "{gadget} ki keemat {value} thi, bill mere paas hai.",
              "The {gadget} was worth {value}, and I have the bill."),
        ),
        L(
            V("वहीं काउंटर पर {d1} को ही शिकायत लिखवाई थी।",
              "Wahin counter par {d1} ko hi shikaayat likhvaai thi.",
              "I lodged the complaint at the counter on {d1} itself."),
            V("अब सिर्फ़ {offered} देने की बात हो रही है।",
              "Ab sirf {offered} dene ki baat ho rahi hai.",
              "Now there is talk of paying only {offered}."),
        ),
        OPT(
            V("बैग की पट्टी टूटी थी, ताला भी उखड़ा हुआ था।",
              "Bag ki patti tooti thi, taala bhi ukhda hua tha.",
              "The strap was broken and the lock had been wrenched off."),
            V("फ़ोटो भी उसी समय खींच ली थीं।",
              "Photo bhi usi samay kheench li theen.",
              "I took photographs at the same time."),
        ),
        L(
            V("न मैंने वज़न से ज़्यादा रखा, न कोई मना चीज़ डाली।",
              "Na maine wazan se zyaada rakha, na koi mana cheez daali.",
              "I did not exceed the weight, nor pack anything prohibited."),
            V("{tag} पर सब कुछ दर्ज है, देख लीजिए।",
              "{tag} par sab kuch darj hai, dekh lijiye.",
              "Everything is recorded on {tag}; please look."),
        ),
        OPT(
            V("{weeks} हफ़्ते से मेल भेज {g_raha} हूँ।",
              "{weeks} hafte se mail bhej {g_raha} hoon.",
              "I have been sending emails for {weeks} weeks."),
            V("हर बार एक ही जवाब आता है।",
              "Har baar ek hi jawaab aata hai.",
              "The same reply comes every time."),
        ),
        OPT(
            V("{value} का नुक़सान {offered} में कैसे पूरा होगा?",
              "{value} ka nuksaan {offered} mein kaise poora hoga?",
              "How can a loss of {value} be covered by {offered}?"),
            V("बिल और फ़ोटो, दोनों भेज {g_chuka} हूँ।",
              "Bill aur photo, donon bhej {g_chuka} hoon.",
              "I have sent both the bill and the photographs."),
        ),
        OPT(
            V("अगर बैग की मरम्मत करवा दीजिए, तो भी चलेगा।",
              "Agar bag ki marammat karva dijiye, to bhi chalega.",
              "If you get the bag repaired, that would do too."),
            V("पर {gadget} का हिसाब अलग से होना चाहिए।",
              "Par {gadget} ka hisaab alag se hona chaahiye.",
              "But the {gadget} should be accounted for separately."),
        ),
        L(
            V("अगर {days} दिन में फ़ैसला नहीं हुआ, तो मैं मंच जा {g_jaunga}।",
              "Agar {days} din mein faisla nahin hua, to main manch ja {g_jaunga}.",
              "If no decision comes within {days} days, I will go to the forum."),
            V("अगर {value} के हिसाब से बन जाए, तो कोई शिकायत नहीं रहेगी।",
              "Agar {value} ke hisaab se ban jaaye, to koi shikaayat nahin rahegi.",
              "If it is worked out against {value}, there will be no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {tag} पर क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki {tag} par kya tay hua.",
              "Please tell me on {phone} what has been settled on {tag}."),
            V("फ़ैसला होते ही {phone} पर ख़बर कर दीजिए।",
              "Faisla hote hi {phone} par khabar kar dijiye.",
              "As soon as a decision is made, let me know on {phone}."),
        ),
    ])


def b_hotel(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), city=S.pick(rng, E.CITY),
        other=S.pick(rng, E.CITY), relation=S.pick(rng, E.RELATION_F),
        rate=rupees(rng.choice([1800, 2600, 3800, 5200])),
        total=rupees(rng.choice([5400, 7800, 11400])),
        extra=rupees(rng.choice([600, 1000, 1600])),
        rooms=small(rng.choice([1, 2, 3])),
        nights=small(rng.choice([2, 3, 4])),
        ref=S.alpha_code(rng, 2, 6, [2, 3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([3, 5, 7])), **g)


sc_hotel = Scenario(
    "hotel_billing", "A hotel adding charges that were not in the booking",
    ["amounts", "numbers", "places", "digits", "negation", "self-correction"],
    b_hotel,
    [
        L(
            V("{greet}, {name} {g_bol}, होटल के बिल में गड़बड़ है।",
              "{greet}, {name} {g_bol}, hotel ke bill mein gadbad hai.",
              "{greet}, this is {name}; there is an error in a hotel bill."),
            V("{greet}, मैं {name} {g_bol} {city} से, बुकिंग {ref} है।",
              "{greet}, main {name} {g_bol} {city} se, booking {ref} hai.",
              "{greet}, this is {name} from {city}; the booking is {ref}."),
            V("{d1} से {nights} रात {other} में रुके थे।",
              "{d1} se {nights} raat {other} mein ruke the.",
              "We stayed {nights} nights in {other} from {d1}."),
            V("{name} {g_bol}, बिल तय रक़म से ज़्यादा बना था।",
              "{name} {g_bol}, bill tay rakam se zyaada bana tha.",
              "This is {name}; the bill came above the agreed amount."),
        ),
        L(
            V("बुकिंग संख्या {ref} है और {rooms} कमरे लिए थे।",
              "Booking sankhya {ref} hai aur {rooms} kamre liye the.",
              "The booking number is {ref} and {rooms} rooms were taken."),
            V("भाव {rate} प्रति रात था, कुल {total} बनना चाहिए था।",
              "Bhaav {rate} prati raat tha, kul {total} banna chaahiye tha.",
              "The rate was {rate} a night, so the total should have been {total}."),
        ),
        L(
            V("ऊपर से {extra} का शुल्क और जोड़ दिया गया।",
              "Oopar se {extra} ka shulk aur jod diya gaya.",
              "On top of that a charge of {extra} was added."),
            V("{extra} कहा, नहीं, सॉरी, उससे भी कुछ ज़्यादा जुड़ा था।",
              "{extra} kaha, nahin, sorry, usse bhi kuch zyaada juda tha.",
              "{extra} was said — no, sorry, somewhat more had been added."),
        ),
        OPT(
            V("नाश्ता शामिल बताया गया था, उसी का पैसा जोड़ा गया।",
              "Naashta shaamil bataaya gaya tha, usi ka paisa joda gaya.",
              "Breakfast was said to be included, and it was charged for."),
            V("ऐप पर भी शामिल ही लिखा था, मैंने देखा था।",
              "App par bhi shaamil hi likha tha, maine dekha tha.",
              "The app also said included; I had seen it."),
        ),
        L(
            V("हमने न कुछ मँगवाया, न कोई सुविधा ली।",
              "Humne na kuch mangvaaya, na koi suvidha li.",
              "We ordered nothing and used no facility."),
            V("{rooms} कमरों के अलावा कुछ नहीं लिया था।",
              "{rooms} kamron ke alaawa kuch nahin liya tha.",
              "Nothing was taken beyond the {rooms} rooms."),
        ),
        OPT(
            V("मेरी {relation} साथ थीं, वे भी गवाह हैं।",
              "Meri {relation} saath theen, we bhi gawaah hain.",
              "My {relation} was with me and can vouch for it."),
            V("हम सुबह जल्दी निकल गए थे।",
              "Hum subah jaldi nikal gaye the.",
              "We left early in the morning."),
        ),
        OPT(
            V("काउंटर पर कहा तो बहस करने लगे।",
              "Counter par kaha to bahas karne lage.",
              "When I raised it at the counter they began arguing."),
            V("जल्दी थी, इसलिए भरकर निकलना पड़ा।",
              "Jaldi thi, isliye bharkar nikalna pada.",
              "We were in a hurry, so I had to pay and leave."),
        ),
        OPT(
            V("{total} देने में कोई आपत्ति नहीं थी।",
              "{total} dene mein koi aapatti nahin thi.",
              "There was no objection to paying {total}."),
            V("बस {extra} का कोई आधार नहीं बनता।",
              "Bas {extra} ka koi aadhaar nahin banta.",
              "There is simply no basis for {extra}."),
        ),
        L(
            V("अगर {days} दिन में {extra} वापस नहीं हुआ, तो मैं शिकायत कर {g_dunga}।",
              "Agar {days} din mein {extra} waapas nahin hua, to main shikaayat kar {g_dunga}.",
              "If {extra} is not refunded within {days} days, I will complain."),
            V("अगर {d2} तक लौट जाए, तो बात यहीं ख़त्म हो जाएगी।",
              "Agar {d2} tak laut jaaye, to baat yahin khatm ho jaayegi.",
              "If it comes back by {d2}, the matter will end here."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या हुआ।",
              "Kripya {phone} par bata dijiye ki {ref} par kya hua.",
              "Please tell me on {phone} what has happened on {ref}."),
            V("पैसा लौटते ही {phone} पर ख़बर कर दीजिए।",
              "Paisa lautte hi {phone} par khabar kar dijiye.",
              "As soon as the money is returned, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_buspass, sc_airport, sc_baggage, sc_hotel]
