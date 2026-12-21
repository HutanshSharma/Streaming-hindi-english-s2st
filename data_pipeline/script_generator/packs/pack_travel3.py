# Travel, third set: homestays, group tours, seat selection, metro cards, forex.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_homestay(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 40)
    return dict(
        name=name, city=S.pick(rng, E.CITY), other=S.pick(rng, E.CITY),
        relation=S.pick(rng, E.RELATION_F),
        rate=rupees(rng.choice([1400, 1900, 2600, 3400])),
        total=rupees(rng.choice([5600, 7600, 10400])),
        advance=rupees(rng.choice([1500, 2500, 4000])),
        rooms=small(rng.choice([2, 3])),
        nights=small(rng.choice([3, 4, 5])),
        people=small(rng.choice([5, 6, 8])),
        ref=S.alpha_code(rng, 2, 6, [2, 3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([5, 7, 10])), **g)


sc_homestay = Scenario(
    "homestay_booking", "Booking rooms in a hill homestay for a family trip",
    ["places", "amounts", "numbers", "dates", "negation", "condition"],
    b_homestay,
    [
        L(
            V("{greet}, {name} {g_bol}, आपके यहाँ कमरे बुक करवाने हैं।",
              "{greet}, {name} {g_bol}, aapke yahaan kamre book karvaane hain.",
              "{greet}, this is {name}; I want to book rooms with you."),
            V("{greet}, मैं {name} {g_bol} {city} से, {people} लोग आ रहे हैं।",
              "{greet}, main {name} {g_bol} {city} se, {people} log aa rahe hain.",
              "{greet}, this is {name} from {city}; {people} people are coming."),
            V("{d1} से {nights} रात के लिए {rooms} कमरे चाहिए।",
              "{d1} se {nights} raat ke liye {rooms} kamre chaahiye.",
              "I need {rooms} rooms for {nights} nights from {d1}."),
            V("{name} {g_bol}, {rate} प्रति रात का भाव सुना है।",
              "{name} {g_bol}, {rate} prati raat ka bhaav suna hai.",
              "This is {name}; I hear the rate is {rate} a night."),
        ),
        L(
            V("{rooms} कमरे {nights} रात के लिए, {d1} से {d2} तक।",
              "{rooms} kamre {nights} raat ke liye, {d1} se {d2} tak.",
              "{rooms} rooms for {nights} nights, from {d1} to {d2}."),
            V("{rate} के हिसाब से कुल {total} बनेगा, यही सही है?",
              "{rate} ke hisaab se kul {total} banega, yahi sahi hai?",
              "At {rate} the total will be {total}; is that right?"),
        ),
        L(
            V("घर में मेरी {relation} बुज़ुर्ग हैं, सीढ़ियाँ मुश्किल हैं।",
              "Ghar mein meri {relation} buzurg hain, seedhiyaan mushkil hain.",
              "My {relation} is elderly and stairs are difficult."),
            V("नीचे वाला कमरा मिल जाए तो बहुत मदद होगी।",
              "Neeche waala kamra mil jaaye to bahut madad hogi.",
              "A ground-floor room would help a great deal."),
        ),
        OPT(
            V("{other} से होते हुए आएँगे, पहुँचने में शाम हो जाएगी।",
              "{other} se hote hue aayenge, pahunchne mein shaam ho jaayegi.",
              "We will come via {other}, so it will be evening by the time we arrive."),
            V("खाने की व्यवस्था वहीं हो जाएगी या बाहर से लेना होगा?",
              "Khaane ki vyavastha wahin ho jaayegi ya baahar se lena hoga?",
              "Will food be arranged there, or will we have to get it outside?"),
        ),
        L(
            V("{people} से ज़्यादा लोग नहीं होंगे, यह पक्का है।",
              "{people} se zyaada log nahin honge, yah pakka hai.",
              "There will not be more than {people} people; that is certain."),
            V("न कोई पालतू जानवर साथ है, न कोई शोर-शराबा होगा।",
              "Na koi paaltu jaanwar saath hai, na koi shor-sharaaba hoga.",
              "There is no pet along, and there will be no noise."),
        ),
        OPT(
            V("{advance} अभी भेज {g_dunga}, बाक़ी पहुँचकर दे {g_dunga}।",
              "{advance} abhi bhej {g_dunga}, baaki pahunchkar de {g_dunga}.",
              "I will send {advance} now and pay the rest on arrival."),
            V("गाड़ी खड़ी करने की जगह है या बाहर रखनी होगी?",
              "Gaadi khadi karne ki jagah hai ya baahar rakhni hogi?",
              "Is there parking, or will the car have to stay outside?"),
        ),
        OPT(
            V("गर्म पानी और कंबल, दोनों का इंतज़ाम रहेगा न?",
              "Garm paani aur kambal, donon ka intazaam rahega na?",
              "Hot water and blankets will both be arranged, will they not?"),
            V("वहाँ ठंड ज़्यादा रहती है, ऐसा सुना है।",
              "Wahaan thand zyaada rehti hai, aisa suna hai.",
              "I hear it gets quite cold there."),
        ),
        OPT(
            V("अगर {d1} को जगह न हो, तो एक दिन आगे-पीछे चल जाएगा।",
              "Agar {d1} ko jagah na ho, to ek din aage-peechhe chal jaayega.",
              "If there is no room on {d1}, a day either way will do."),
            V("{nights} रात से कम भी चल जाएगा, अगर ज़रूरत हो।",
              "{nights} raat se kam bhi chal jaayega, agar zaroorat ho.",
              "Fewer than {nights} nights will also do, if necessary."),
        ),
        L(
            V("अगर {days} दिन में पक्का नहीं हुआ, तो मैं कहीं और देख {g_lunga}।",
              "Agar {days} din mein pakka nahin hua, to main kahin aur dekh {g_lunga}.",
              "If it is not confirmed within {days} days, I will look elsewhere."),
            V("अगर {total} पर बात बन जाए, तो मैं आज ही {advance} भेज {g_dunga}।",
              "Agar {total} par baat ban jaaye, to main aaj hi {advance} bhej {g_dunga}.",
              "If it is agreed at {total}, I will send {advance} today itself."),
        ),
        L(
            V("कृपया {phone} पर बुकिंग संख्या {ref} भिजवा दीजिए।",
              "Kripya {phone} par booking sankhya {ref} bhijva dijiye.",
              "Please have the booking number {ref} sent to {phone}."),
            V("पक्का होते ही {phone} पर मैसेज कर दीजिए।",
              "Pakka hote hi {phone} par message kar dijiye.",
              "Once it is confirmed, send a message to {phone}."),
        ),
    ])


def b_grouptour(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 15, 60)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), city=S.pick(rng, E.CITY),
        other=S.pick(rng, E.CITY),
        per=rupees(rng.choice([14000, 19000, 26000, 34000])),
        total=rupees(rng.choice([56000, 76000, 104000])),
        advance=rupees(rng.choice([10000, 15000, 25000])),
        people=small(rng.choice([4, 5, 6])),
        days_trip=small(rng.choice([5, 7, 9])),
        ref=S.alpha_code(rng, 2, 7, [2, 3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([7, 10, 15])), **g)


sc_grouptour = Scenario(
    "group_tour", "Settling what a tour package actually includes",
    ["organisations", "amounts", "numbers", "places", "negation", "condition"],
    b_grouptour,
    [
        L(
            V("{greet}, {name} {g_bol}, एक टूर पैकेज के बारे में पूछना है।",
              "{greet}, {name} {g_bol}, ek tour package ke baare mein poochhna hai.",
              "{greet}, this is {name}; I want to ask about a tour package."),
            V("{greet}, मैं {name} {g_bol} {city} से, {people} लोग जाएँगे।",
              "{greet}, main {name} {g_bol} {city} se, {people} log jaayenge.",
              "{greet}, this is {name} from {city}; {people} people will travel."),
            V("{d1} से {days_trip} दिन का कार्यक्रम देखा था।",
              "{d1} se {days_trip} din ka kaaryakram dekha tha.",
              "I looked at the {days_trip} day itinerary starting {d1}."),
            V("{name} {g_bol}, {per} प्रति व्यक्ति बताया गया था।",
              "{name} {g_bol}, {per} prati vyakti bataaya gaya tha.",
              "This is {name}; {per} a head was quoted."),
        ),
        L(
            V("{people} लोगों के लिए {days_trip} दिन का चाहिए, {d1} से।",
              "{people} logon ke liye {days_trip} din ka chaahiye, {d1} se.",
              "I need {days_trip} days for {people} people, from {d1}."),
            V("{per} के हिसाब से कुल {total} बनेगा, यही सही है?",
              "{per} ke hisaab se kul {total} banega, yahi sahi hai?",
              "At {per} the total will be {total}; is that right?"),
        ),
        L(
            V("{per} में खाना और कमरा, दोनों शामिल हैं क्या?",
              "{per} mein khaana aur kamra, donon shaamil hain kya?",
              "Does {per} include both food and the room?"),
            V("{other} तक की गाड़ी भी इसी में है या अलग लगेगी?",
              "{other} tak ki gaadi bhi isi mein hai ya alag lagegi?",
              "Is transport to {other} included, or charged separately?"),
        ),
        OPT(
            V("पिछली बार दूसरी कंपनी से गए थे, बहुत छिपे ख़र्च निकले।",
              "Pichhli baar doosri company se gaye the, bahut chhipe kharch nikle.",
              "Last time we went with another company and there were many hidden costs."),
            V("इसीलिए सब कुछ पहले से साफ़ कर लेना {g_chahta}।",
              "Isiliye sab kuch pehle se saaf kar lena {g_chahta}.",
              "That is why I want everything clear in advance."),
        ),
        L(
            V("{people} से ज़्यादा लोग नहीं होंगे, और न कोई बच्चा है।",
              "{people} se zyaada log nahin honge, aur na koi bachcha hai.",
              "There will not be more than {people} people, and there is no child."),
            V("न किसी को अलग कमरा चाहिए, न कोई ख़ास खाना।",
              "Na kisi ko alag kamra chaahiye, na koi khaas khaana.",
              "Nobody needs a separate room, and nobody needs special food."),
        ),
        OPT(
            V("{advance} अभी दे {g_dunga}, बाक़ी चलने से पहले।",
              "{advance} abhi de {g_dunga}, baaki chalne se pehle.",
              "I will pay {advance} now and the rest before departure."),
            V("अगर कोई न जा सका, तो उसका पैसा वापस होगा क्या?",
              "Agar koi na ja saka, to uska paisa waapas hoga kya?",
              "If somebody cannot travel, will their money be refunded?"),
        ),
        OPT(
            V("प्रवेश शुल्क भी {per} में शामिल है या अलग देना होगा?",
              "Pravesh shulk bhi {per} mein shaamil hai ya alag dena hoga?",
              "Are entry fees included in {per}, or paid separately?"),
            V("कार्यक्रम लिखकर {phone} पर भेज दीजिए।",
              "Kaaryakram likhkar {phone} par bhej dijiye.",
              "Please write out the itinerary and send it to {phone}."),
        ),
        OPT(
            V("{d2} तक फ़ैसला कर लेंगे, टिकट भी तभी करवानी है।",
              "{d2} tak faisla kar lenge, ticket bhi tabhi karvaani hai.",
              "We will decide by {d2}; the tickets have to be booked then too."),
            V("{company} का नाम किसी ने बताया था, इसलिए फ़ोन किया।",
              "{company} ka naam kisi ne bataaya tha, isliye phone kiya.",
              "Somebody mentioned {company}'s name, which is why I rang."),
        ),
        L(
            V("अगर {days} दिन में ब्योरा नहीं मिला, तो मैं कहीं और देख {g_lunga}।",
              "Agar {days} din mein byora nahin mila, to main kahin aur dekh {g_lunga}.",
              "If I do not get the details within {days} days, I will look elsewhere."),
            V("अगर {total} में सब कुछ आ जाए, तो मैं {advance} आज ही भेज {g_dunga}।",
              "Agar {total} mein sab kuch aa jaaye, to main {advance} aaj hi bhej {g_dunga}.",
              "If everything is covered within {total}, I will send {advance} today."),
        ),
        L(
            V("कृपया {phone} पर {ref} का पूरा ब्योरा भेज दीजिए।",
              "Kripya {phone} par {ref} ka poora byora bhej dijiye.",
              "Please send the full details of {ref} to {phone}."),
            V("कुछ तय हो जाए तो {phone} पर ख़बर कर दीजिए।",
              "Kuch tay ho jaaye to {phone} par khabar kar dijiye.",
              "Once something is settled, let me know on {phone}."),
        ),
    ])


def b_seat(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 25)
    return dict(
        name=name, train=S.pick(rng, E.TRAIN), city=S.pick(rng, E.CITY),
        other=S.pick(rng, E.CITY), relation=S.pick(rng, E.RELATION_F),
        fare=rupees(rng.choice([1200, 1850, 2400, 3200])),
        charge=rupees(rng.choice([200, 350, 500])),
        pnr=S.numeric_code(rng, 10, [3, 3, 4], style=st),
        seats=small(rng.choice([2, 3, 4])),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([5, 6, 7]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([2, 3, 5])), **g)


sc_seat = Scenario(
    "seat_allotment", "Family seats scattered across a train after booking together",
    ["places", "amounts", "numbers", "digits", "negation", "condition"],
    b_seat,
    [
        L(
            V("{greet}, {name} {g_bol}, सीटों को लेकर एक दिक़्क़त है।",
              "{greet}, {name} {g_bol}, seaton ko lekar ek dikkat hai.",
              "{greet}, this is {name}; there is a problem with the seats."),
            V("{greet}, मैं {name} {g_bol} {city} से, पीएनआर {pnr} है।",
              "{greet}, main {name} {g_bol} {city} se, PNR {pnr} hai.",
              "{greet}, this is {name} from {city}; the PNR is {pnr}."),
            V("{d1} को {train} से {other} जाना है, {seats} टिकट हैं।",
              "{d1} ko {train} se {other} jaana hai, {seats} ticket hain.",
              "On {d1} we travel to {other} by {train}; there are {seats} tickets."),
            V("{name} {g_bol}, सबकी सीटें अलग-अलग डिब्बों में पड़ गई हैं।",
              "{name} {g_bol}, sabki seaten alag-alag dibbon mein pad gayi hain.",
              "This is {name}; everyone's seats have fallen in different coaches."),
        ),
        L(
            V("पीएनआर {pnr} है और उसमें {seats} यात्री हैं।",
              "PNR {pnr} hai aur usmein {seats} yaatri hain.",
              "The PNR is {pnr} and it has {seats} passengers."),
            V("एक साथ बुक किया था, {fare} प्रति टिकट लगा था।",
              "Ek saath book kiya tha, {fare} prati ticket laga tha.",
              "I booked them together, at {fare} a ticket."),
        ),
        L(
            V("मेरी {relation} बुज़ुर्ग हैं, अकेले सफ़र नहीं कर सकतीं।",
              "Meri {relation} buzurg hain, akele safar nahin kar saktin.",
              "My {relation} is elderly and cannot travel alone."),
            V("कम से कम दो सीटें पास-पास हो जाएँ, तो काम चल जाएगा।",
              "Kam se kam do seaten paas-paas ho jaayen, to kaam chal jaayega.",
              "If even two seats can be together, it will do."),
        ),
        OPT(
            V("{time} पर गाड़ी चलती है, चढ़ना भी मुश्किल होता है।",
              "{time} par gaadi chalti hai, chadhna bhi mushkil hota hai.",
              "The train leaves at {time}, and boarding is difficult too."),
            V("अलग डिब्बों में होने से सामान भी बँट जाएगा।",
              "Alag dibbon mein hone se saamaan bhi bant jaayega.",
              "Being in different coaches will split the luggage too."),
        ),
        L(
            V("मैंने एक ही बार में सब टिकट लिए थे।",
              "Maine ek hi baar mein sab ticket liye the.",
              "I took all the tickets in a single booking."),
            V("{pnr} पर सबका नाम एक साथ दर्ज है, अलग नहीं।",
              "{pnr} par sabka naam ek saath darj hai, alag nahin.",
              "All the names are recorded together on {pnr}, not separately."),
        ),
        OPT(
            V("अगर {charge} और लगे, तो भी मुझे मंज़ूर है।",
              "Agar {charge} aur lage, to bhi mujhe manzoor hai.",
              "Even if {charge} more is payable, that is acceptable to me."),
            V("बस सीटें एक डिब्बे में हो जाएँ, यही चाहिए।",
              "Bas seaten ek dibbe mein ho jaayen, yahi chaahiye.",
              "I only want the seats to be in one coach."),
        ),
        OPT(
            V("चलने से पहले बदली जा सकती हैं, ऐसा सुना है।",
              "Chalne se pehle badli ja sakti hain, aisa suna hai.",
              "I hear they can be changed before departure."),
            V("अगर ऐसा हो सकता है, तो {d2} तक करवा दीजिए।",
              "Agar aisa ho sakta hai, to {d2} tak karva dijiye.",
              "If that is possible, please have it done by {d2}."),
        ),
        OPT(
            V("{other} में {d2} को एक कार्यक्रम है, जाना ज़रूरी है।",
              "{other} mein {d2} ko ek kaaryakram hai, jaana zaroori hai.",
              "There is a function in {other} on {d2}; travelling is necessary."),
            V("टिकट रद्द करवाना मुश्किल होगा, इतनी देर में।",
              "Ticket radd karvaana mushkil hoga, itni der mein.",
              "Cancelling the tickets at this stage would be hard."),
        ),
        L(
            V("अगर {days} दिन में सीटें नहीं बदलीं, तो सफ़र मुश्किल हो जाएगा।",
              "Agar {days} din mein seaten nahin badleen, to safar mushkil ho jaayega.",
              "If the seats are not changed within {days} days, the journey will be difficult."),
            V("अगर दो सीटें साथ मिल जाएँ, तो बाक़ी हम सँभाल लेंगे।",
              "Agar do seaten saath mil jaayen, to baaki hum sambhaal lenge.",
              "If two seats come together, we will manage the rest."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {pnr} पर क्या हो सकता है।",
              "Kripya {phone} par bata dijiye ki {pnr} par kya ho sakta hai.",
              "Please tell me on {phone} what can be done on {pnr}."),
            V("बदलाव होते ही {phone} पर ख़बर कर दीजिए।",
              "Badlaav hote hi {phone} par khabar kar dijiye.",
              "As soon as a change is made, let me know on {phone}."),
        ),
    ])


def b_forex(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), shop=S.pick(rng, E.SHOP),
        city=S.pick(rng, E.CITY), child=S.person(rng),
        amount=S.lakh_amount(rng, 2, 8)[0],
        charge=rupees(rng.choice([800, 1500, 2400])),
        rate=rupees(rng.choice([84, 88, 92])),
        ref=S.alpha_code(rng, 2, 7, [2, 3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([3, 5, 7, 10])), **g)


sc_forex = Scenario(
    "forex_card", "Loading a travel card for a student going abroad",
    ["amounts", "organisations", "numbers", "digits", "negation", "condition"],
    b_forex,
    [
        L(
            V("{greet}, {name} {g_bol}, विदेशी मुद्रा का कार्ड बनवाना है।",
              "{greet}, {name} {g_bol}, videshi mudra ka card banvaana hai.",
              "{greet}, this is {name}; I need a foreign currency card made."),
            V("{greet}, मैं {name} {g_bol} {city} से, {child} बाहर पढ़ने जा रही है।",
              "{greet}, main {name} {g_bol} {city} se, {child} baahar padhne ja rahi hai.",
              "{greet}, this is {name} from {city}; {child} is going abroad to study."),
            V("{d1} को उड़ान है, उससे पहले कार्ड चाहिए।",
              "{d1} ko udaan hai, usse pehle card chaahiye.",
              "The flight is on {d1}, and the card is needed before that."),
            V("{name} {g_bol}, {amount} डलवाने हैं, यह हो जाएगा?",
              "{name} {g_bol}, {amount} dalvaane hain, yah ho jaayega?",
              "This is {name}; I need {amount} loaded — can that be done?"),
        ),
        L(
            V("{amount} का कार्ड चाहिए, {child} के नाम पर।",
              "{amount} ka card chaahiye, {child} ke naam par.",
              "I need a card for {amount}, in {child}'s name."),
            V("आज का भाव {rate} सुना है, यही रहेगा न?",
              "Aaj ka bhaav {rate} suna hai, yahi rahega na?",
              "I hear today's rate is {rate}; will that hold?"),
        ),
        L(
            V("{bank} में खाता पहले से है, वहीं से कटवा {g_dunga}।",
              "{bank} mein khaata pehle se hai, wahin se katva {g_dunga}.",
              "The account is already with {bank}, and I will have it debited there."),
            V("{charge} शुल्क अलग से लगेगा या इसी में है?",
              "{charge} shulk alag se lagega ya isi mein hai?",
              "Will the {charge} fee be separate, or is it included?"),
        ),
        OPT(
            V("{child} का वीज़ा और प्रवेश पत्र, दोनों तैयार हैं।",
              "{child} ka visa aur pravesh patra, donon taiyaar hain.",
              "{child}'s visa and admission letter are both ready."),
            V("जो काग़ज़ चाहिए, {phone} पर बता दीजिए, ले आ {g_jaunga}।",
              "Jo kaagaz chaahiye, {phone} par bata dijiye, le aa {g_jaunga}.",
              "Tell me on {phone} what papers are needed and I will bring them."),
        ),
        L(
            V("न पहले कभी ऐसा कार्ड बनवाया, न मुझे तरीक़ा पता है।",
              "Na pehle kabhi aisa card banvaaya, na mujhe tareeka pata hai.",
              "I have never had such a card made, and I do not know the procedure."),
            V("{amount} से ज़्यादा डलवाने की ज़रूरत नहीं है।",
              "{amount} se zyaada dalvaane ki zaroorat nahin hai.",
              "There is no need to load more than {amount}."),
        ),
        OPT(
            V("{shop} वालों ने कहा था कि बैंक से सस्ता पड़ता है।",
              "{shop} waalon ne kaha tha ki bank se sasta padta hai.",
              "The people at {shop} said it comes cheaper than the bank."),
            V("पर मुझे भरोसे वाली जगह से ही करवाना है।",
              "Par mujhe bharose waali jagah se hi karvaana hai.",
              "But I want it done somewhere I can trust."),
        ),
        OPT(
            V("वहाँ पहुँचकर पैसे निकालने पर भी शुल्क लगता है क्या?",
              "Wahaan pahunchkar paise nikaalne par bhi shulk lagta hai kya?",
              "Is there a charge for withdrawing money after reaching there too?"),
            V("यह भी बता दीजिए, ताकि {child} को पहले से पता रहे।",
              "Yah bhi bata dijiye, taaki {child} ko pehle se pata rahe.",
              "Do tell me that as well, so {child} knows in advance."),
        ),
        OPT(
            V("अगर कार्ड खो जाए, तो वहाँ से कैसे बनेगा?",
              "Agar card kho jaaye, to wahaan se kaise banega?",
              "If the card is lost, how will it be replaced from there?"),
            V("{ref} पर यह सब लिखा मिल जाए तो अच्छा रहेगा।",
              "{ref} par yah sab likha mil jaaye to achchha rahega.",
              "It would be good to have all this written on {ref}."),
        ),
        L(
            V("अगर {days} दिन में कार्ड नहीं बना, तो {d1} की उड़ान निकल जाएगी।",
              "Agar {days} din mein card nahin bana, to {d1} ki udaan nikal jaayegi.",
              "If the card is not made within {days} days, the flight on {d1} will be missed."),
            V("अगर {rate} पर ही मिल जाए, तो मैं {d2} को ही करवा {g_lunga}।",
              "Agar {rate} par hi mil jaaye, to main {d2} ko hi karva {g_lunga}.",
              "If I get it at {rate}, I will have it done on {d2} itself."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि कब आना है।",
              "Kripya {phone} par bata dijiye ki kab aana hai.",
              "Please tell me on {phone} when I should come."),
            V("कार्ड तैयार होते ही {phone} पर ख़बर कर दीजिए।",
              "Card taiyaar hote hi {phone} par khabar kar dijiye.",
              "As soon as the card is ready, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_homestay, sc_grouptour, sc_seat, sc_forex]
