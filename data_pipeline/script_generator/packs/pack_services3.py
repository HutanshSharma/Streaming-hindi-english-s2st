# Hired help, third set: AC installation, borewell, welding, pest-free certificates.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_acinstall(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), company=S.pick(rng, E.COMPANY),
        apartment=S.pick(rng, E.APARTMENT), locality=S.pick(rng, E.LOCALITY),
        price=rupees(rng.choice([32000, 42000, 56000])),
        charge=rupees(rng.choice([1500, 2500, 4000])),
        extra=rupees(rng.choice([800, 1400, 2200])),
        order=S.alpha_code(rng, 2, 7, [2, 3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([10, 11]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([2, 3, 5])), **g)


sc_acinstall = Scenario(
    "ac_installation", "An air-conditioner installation billed above the quote",
    ["organisations", "amounts", "times", "digits", "negation", "self-correction"],
    b_acinstall,
    [
        L(
            V("{greet}, {name} {g_bol}, एसी लगाने का ख़र्च बढ़ा दिया गया है।",
              "{greet}, {name} {g_bol}, AC lagaane ka kharch badha diya gaya hai.",
              "{greet}, this is {name}; the cost of fitting an air-conditioner has been raised."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, ऑर्डर {order} है।",
              "{greet}, main {name} {g_bol} {apartment} se, order {order} hai.",
              "{greet}, this is {name} from {apartment}; the order is {order}."),
            V("{d1} को {price} में एसी लिया था।",
              "{d1} ko {price} mein AC liya tha.",
              "On {d1} I bought the air-conditioner for {price}."),
            V("{name} {g_bol}, फ़िटिंग का {charge} बताया गया था।",
              "{name} {g_bol}, fitting ka {charge} bataaya gaya tha.",
              "This is {name}; the fitting charge quoted was {charge}."),
        ),
        L(
            V("ऑर्डर संख्या {order} है और {price} का भुगतान हो चुका है।",
              "Order sankhya {order} hai aur {price} ka bhugtaan ho chuka hai.",
              "The order number is {order} and {price} has been paid."),
            V("फ़िटिंग {charge} में होनी थी, यही बताया गया था।",
              "Fitting {charge} mein honi thi, yahi bataaya gaya tha.",
              "The fitting was to be within {charge}; that is what I was told."),
        ),
        L(
            V("अब {extra} और माँगा जा रहा है, पाइप के नाम पर।",
              "Ab {extra} aur maanga ja raha hai, pipe ke naam par.",
              "Now {extra} more is being demanded, on account of piping."),
            V("{extra} कहा, नहीं, सॉरी, उससे भी कुछ ज़्यादा माँगा गया था।",
              "{extra} kaha, nahin, sorry, usse bhi kuch zyaada maanga gaya tha.",
              "{extra} was said — no, sorry, somewhat more than that."),
        ),
        OPT(
            V("खिड़की और बिजली, दोनों पहले से तैयार थे।",
              "Khidki aur bijli, donon pehle se taiyaar the.",
              "The window and the wiring were both ready beforehand."),
            V("आदमी को कुछ तोड़ना भी नहीं पड़ा।",
              "Aadmi ko kuch todna bhi nahin pada.",
              "The man did not even have to break anything."),
        ),
        L(
            V("मैंने न जगह बदली, न कोई नई माँग रखी।",
              "Maine na jagah badli, na koi nayi maang rakhi.",
              "I did not change the location, nor make any new demand."),
            V("{order} पर जो तय हुआ था, वही माँग {g_raha} हूँ।",
              "{order} par jo tay hua tha, wahi maang {g_raha} hoon.",
              "I am only asking for what was settled on {order}."),
        ),
        OPT(
            V("{time} का समय दिया गया था, आदमी दोपहर में आया।",
              "{time} ka samay diya gaya tha, aadmi dopahar mein aaya.",
              "The time given was {time}, and the man came in the afternoon."),
            V("पूरा दिन घर पर रुकना पड़ा।",
              "Poora din ghar par rukna pada.",
              "I had to stay at home the whole day."),
        ),
        OPT(
            V("{locality} में बाक़ी लोगों से {charge} ही लिया गया।",
              "{locality} mein baaki logon se {charge} hi liya gaya.",
              "Others in {locality} were charged only {charge}."),
            V("मुझसे ज़्यादा क्यों, यह समझ नहीं आया।",
              "Mujhse zyaada kyon, yah samajh nahin aaya.",
              "Why more from me, I do not understand."),
        ),
        OPT(
            V("अगर {extra} जायज़ है, तो काग़ज़ पर दिखा दीजिए।",
              "Agar {extra} jaayaz hai, to kaagaz par dikha dijiye.",
              "If {extra} is legitimate, show it to me on paper."),
            V("{company} का नियम भी बता दीजिए।",
              "{company} ka niyam bhi bata dijiye.",
              "Do tell me {company}'s rule as well."),
        ),
        L(
            V("अगर {days} दिन में हिसाब साफ़ नहीं हुआ, तो मैं शिकायत कर {g_dunga}।",
              "Agar {days} din mein hisaab saaf nahin hua, to main shikaayat kar {g_dunga}.",
              "If the account is not cleared within {days} days, I will complain."),
            V("अगर {charge} पर ही बात बने, तो मैं आज ही दे {g_dunga}।",
              "Agar {charge} par hi baat bane, to main aaj hi de {g_dunga}.",
              "If it is settled at {charge}, I will pay today itself."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {order} पर क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki {order} par kya tay hua.",
              "Please tell me on {phone} what has been settled on {order}."),
            V("तय होते ही {phone} पर ख़बर कर दीजिए।",
              "Tay hote hi {phone} par khabar kar dijiye.",
              "As soon as it is settled, let me know on {phone}."),
        ),
    ])


def b_borewell(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, village=S.pick(rng, E.VILLAGE), city=S.pick(rng, E.CITY),
        shop=S.pick(rng, E.SHOP), crop=S.pick(rng, E.CROP),
        rate=rupees(rng.choice([180, 240, 320, 420])),
        feet=small(rng.choice([180, 250, 320, 400])),
        total=S.lakh_amount(rng, 1, 3)[0],
        advance=rupees(rng.choice([10000, 20000, 35000])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([3, 5, 7])), **g)


sc_borewell = Scenario(
    "borewell_drilling", "Fixing terms for drilling a borewell",
    ["places", "amounts", "numbers", "digits", "negation", "condition"],
    b_borewell,
    [
        L(
            V("{greet}, {name} {g_bol} {village} से, बोरवेल करवाना है।",
              "{greet}, {name} {g_bol} {village} se, borewell karvaana hai.",
              "{greet}, this is {name} from {village}; I need a borewell drilled."),
            V("{greet}, मैं {name} {g_bol}, खेत में पानी चाहिए।",
              "{greet}, main {name} {g_bol}, khet mein paani chaahiye.",
              "{greet}, this is {name}; water is needed in the field."),
            V("{d1} से काम शुरू करवाना है, {crop} बोनी है।",
              "{d1} se kaam shuru karvaana hai, {crop} boni hai.",
              "I want the work to start from {d1}; {crop} is to be sown."),
            V("{name} {g_bol}, {rate} प्रति फ़ुट का भाव सुना है।",
              "{name} {g_bol}, {rate} prati foot ka bhaav suna hai.",
              "This is {name}; I hear the rate is {rate} a foot."),
        ),
        L(
            V("क़रीब {feet} फ़ुट तक जाना पड़ेगा, ऐसा बताया गया है।",
              "Kareeb {feet} foot tak jaana padega, aisa bataaya gaya hai.",
              "It will have to go about {feet} feet deep, as I am told."),
            V("{rate} के हिसाब से कुल {total} के आसपास बैठेगा?",
              "{rate} ke hisaab se kul {total} ke aaspaas baithega?",
              "At {rate} will the total come to around {total}?"),
        ),
        L(
            V("पड़ोस के खेत में {feet} फ़ुट पर पानी मिला था।",
              "Pados ke khet mein {feet} foot par paani mila tha.",
              "In the neighbouring field water was found at {feet} feet."),
            V("अगर पानी न निकले, तो क्या हिसाब बनेगा?",
              "Agar paani na nikle, to kya hisaab banega?",
              "If no water comes, how will the account be settled?"),
        ),
        OPT(
            V("रास्ता पक्का है, गाड़ी खेत तक आ जाएगी।",
              "Raasta pakka hai, gaadi khet tak aa jaayegi.",
              "The track is firm; the rig can reach the field."),
            V("बिजली और पानी का इंतज़ाम वहीं है।",
              "Bijli aur paani ka intazaam wahin hai.",
              "Electricity and water are available there."),
        ),
        L(
            V("पाइप और केसिंग का ख़र्च {total} में शामिल रहेगा न?",
              "Pipe aur casing ka kharch {total} mein shaamil rahega na?",
              "Will the pipe and casing cost be included in {total}?"),
            V("न बाद में कुछ और जोड़ा जाए, न भाव बदला जाए।",
              "Na baad mein kuch aur joda jaaye, na bhaav badla jaaye.",
              "Nothing should be added later, and the rate should not change."),
        ),
        OPT(
            V("{advance} अभी दे {g_dunga}, बाक़ी काम पूरा होने पर।",
              "{advance} abhi de {g_dunga}, baaki kaam poora hone par.",
              "I will pay {advance} now and the rest on completion."),
            V("मज़दूर मैं अपने लगा {g_dunga}, अगर ज़रूरत हो।",
              "Mazdoor main apne laga {g_dunga}, agar zaroorat ho.",
              "I will put my own labourers on it, if needed."),
        ),
        OPT(
            V("{shop} से मोटर भी लेनी होगी, वह अलग से।",
              "{shop} se motor bhi leni hogi, wah alag se.",
              "A motor will also have to be bought from {shop}, separately."),
            V("उसका भाव भी बता दीजिए, तो हिसाब बन जाएगा।",
              "Uska bhaav bhi bata dijiye, to hisaab ban jaayega.",
              "Tell me that rate too and I can work it out."),
        ),
        OPT(
            V("{city} से आने में आपको कितना समय लगेगा?",
              "{city} se aane mein aapko kitna samay lagega?",
              "How long will it take you to come from {city}?"),
            V("{d2} तक आ जाइए, तो बुवाई समय पर हो जाएगी।",
              "{d2} tak aa jaaiye, to buvaai samay par ho jaayegi.",
              "Come by {d2} and the sowing can be done on time."),
        ),
        L(
            V("अगर {days} दिन में काम शुरू नहीं हुआ, तो मौसम निकल जाएगा।",
              "Agar {days} din mein kaam shuru nahin hua, to mausam nikal jaayega.",
              "If the work does not start within {days} days, the season will go."),
            V("अगर {rate} पर तय हो जाए, तो मैं {advance} आज ही दे {g_dunga}।",
              "Agar {rate} par tay ho jaaye, to main {advance} aaj hi de {g_dunga}.",
              "If it is settled at {rate}, I will pay {advance} today."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki {ref} par kya tay hua.",
              "Please tell me on {phone} what has been settled on {ref}."),
            V("गाड़ी चलते ही {phone} पर ख़बर कर दीजिए।",
              "Gaadi chalte hi {phone} par khabar kar dijiye.",
              "As soon as the rig sets off, let me know on {phone}."),
        ),
    ])


def b_welding(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), apartment=S.pick(rng, E.APARTMENT),
        locality=S.pick(rng, E.LOCALITY),
        rate=rupees(rng.choice([180, 240, 320])),
        total=rupees(rng.choice([14000, 22000, 35000])),
        advance=rupees(rng.choice([4000, 7000, 12000])),
        feet=small(rng.choice([40, 60, 90, 120])),
        ref=S.numeric_code(rng, 5, [5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 7)),
        days=small(rng.choice([3, 5, 7])), **g)


sc_welding = Scenario(
    "grill_work", "Window grilles ordered and fitted badly",
    ["amounts", "numbers", "places", "digits", "negation", "condition"],
    b_welding,
    [
        L(
            V("{greet}, {name} {g_bol}, ग्रिल का काम ठीक नहीं हुआ।",
              "{greet}, {name} {g_bol}, grill ka kaam theek nahin hua.",
              "{greet}, this is {name}; the grille work has not been done properly."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, पर्ची {ref} है।",
              "{greet}, main {name} {g_bol} {apartment} se, parchi {ref} hai.",
              "{greet}, this is {name} from {apartment}; the slip is {ref}."),
            V("{d1} को {feet} फ़ुट का काम करवाया था।",
              "{d1} ko {feet} foot ka kaam karvaaya tha.",
              "On {d1} I had {feet} feet of work done."),
            V("{name} {g_bol}, लगाते ही जोड़ खुलने लगे।",
              "{name} {g_bol}, lagaate hi jod khulne lage.",
              "This is {name}; the joints started opening as soon as it was fitted."),
        ),
        L(
            V("पर्ची संख्या {ref} है और भाव {rate} प्रति फ़ुट था।",
              "Parchi sankhya {ref} hai aur bhaav {rate} prati foot tha.",
              "The slip number is {ref} and the rate was {rate} a foot."),
            V("कुल {total} तय हुआ था, {advance} दे {g_chuka} हूँ।",
              "Kul {total} tay hua tha, {advance} de {g_chuka} hoon.",
              "The total settled was {total}, and I have paid {advance}."),
        ),
        L(
            V("वेल्डिंग कमज़ोर है, हाथ लगाने से हिलती है।",
              "Welding kamzor hai, haath lagaane se hilti hai.",
              "The welding is weak; it moves when touched."),
            V("रंग भी ठीक से नहीं किया गया, जंग लगने लगेगी।",
              "Rang bhi theek se nahin kiya gaya, jang lagne lagegi.",
              "The painting was not done properly either; it will start rusting."),
        ),
        OPT(
            V("{apartment} पहली मंज़िल पर है, सुरक्षा के लिए ही लगवाई थी।",
              "{apartment} pehli manzil par hai, suraksha ke liye hi lagvaai thi.",
              "{apartment} is on the first floor; it was fitted for security."),
            V("ऐसी ग्रिल से कोई फ़ायदा नहीं।",
              "Aisi grill se koi faayda nahin.",
              "A grille like this serves no purpose."),
        ),
        L(
            V("मैंने न नाप बदली, न सस्ता लोहा माँगा।",
              "Maine na naap badli, na sasta loha maanga.",
              "I did not change the measurements, nor ask for cheap iron."),
            V("{ref} पर जो तय हुआ था, वही माँग {g_raha} हूँ।",
              "{ref} par jo tay hua tha, wahi maang {g_raha} hoon.",
              "I am only asking for what was settled on {ref}."),
        ),
        OPT(
            V("{locality} में आपका काम देखकर ही दिया था।",
              "{locality} mein aapka kaam dekhkar hi diya tha.",
              "I gave you the work only after seeing it in {locality}."),
            V("वहाँ तो सब ठीक लगा था।",
              "Wahaan to sab theek laga tha.",
              "There everything looked fine."),
        ),
        OPT(
            V("{weeks} हफ़्ते से ठीक करवाने की कोशिश कर {g_raha} हूँ।",
              "{weeks} hafte se theek karvaane ki koshish kar {g_raha} hoon.",
              "I have been trying to get it fixed for {weeks} weeks."),
            V("हर बार कहा जाता है कि आदमी भेज देंगे।",
              "Har baar kaha jaata hai ki aadmi bhej denge.",
              "Every time I am told a man will be sent."),
        ),
        OPT(
            V("बाक़ी {total} देने को तैयार हूँ, अगर काम ठीक हो जाए।",
              "Baaki {total} dene ko taiyaar hoon, agar kaam theek ho jaaye.",
              "I am ready to pay the rest of {total} if the work is put right."),
            V("वरना {advance} में ही हिसाब कर लीजिए।",
              "Varna {advance} mein hi hisaab kar lijiye.",
              "Otherwise settle it within the {advance}."),
        ),
        L(
            V("अगर {days} दिन में ठीक नहीं हुआ, तो मैं किसी और से करवा {g_lunga}।",
              "Agar {days} din mein theek nahin hua, to main kisi aur se karva {g_lunga}.",
              "If it is not fixed within {days} days, I will get it done by somebody else."),
            V("अगर {d2} तक काम पूरा हो जाए, तो कोई शिकायत नहीं रहेगी।",
              "Agar {d2} tak kaam poora ho jaaye, to koi shikaayat nahin rahegi.",
              "If the work is completed by {d2}, there will be no complaint."),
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


def b_movers2(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), apartment=S.pick(rng, E.APARTMENT),
        locality=S.pick(rng, E.LOCALITY), appliance=S.pick(rng, E.APPLIANCE),
        quote=rupees(rng.choice([6000, 9500, 14000])),
        value=rupees(rng.choice([18000, 32000, 50000])),
        offered=rupees(rng.choice([2000, 4000, 7000])),
        ref=S.alpha_code(rng, 2, 6, [2, 3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([3, 5, 7])),
        weeks=small(rng.randrange(2, 6)), **g)


sc_movers2 = Scenario(
    "moving_damage", "An appliance damaged during a local move",
    ["amounts", "organisations", "products", "digits", "negation", "self-correction"],
    b_movers2,
    [
        L(
            V("{greet}, {name} {g_bol}, शिफ़्टिंग में सामान टूट गया।",
              "{greet}, {name} {g_bol}, shifting mein saamaan toot gaya.",
              "{greet}, this is {name}; goods were damaged during a move."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, बुकिंग {ref} है।",
              "{greet}, main {name} {g_bol} {apartment} se, booking {ref} hai.",
              "{greet}, this is {name} from {apartment}; the booking is {ref}."),
            V("{d1} को सामान शिफ़्ट करवाया था, {quote} दिए था।",
              "{d1} ko saamaan shift karvaaya tha, {quote} diye the.",
              "I had the goods moved on {d1} and paid {quote}."),
            V("{name} {g_bol}, {appliance} टूटकर पहुँचा।",
              "{name} {g_bol}, {appliance} tootkar pahuncha.",
              "This is {name}; the {appliance} arrived broken."),
        ),
        L(
            V("बुकिंग संख्या {ref} है और {quote} का भुगतान हो चुका है।",
              "Booking sankhya {ref} hai aur {quote} ka bhugtaan ho chuka hai.",
              "The booking number is {ref} and {quote} has been paid."),
            V("{appliance} की क़ीमत {value} थी, बिल मेरे पास है।",
              "{appliance} ki keemat {value} thi, bill mere paas hai.",
              "The {appliance} was worth {value}, and I have the bill."),
        ),
        L(
            V("अब सिर्फ़ {offered} देने की बात हो रही है।",
              "Ab sirf {offered} dene ki baat ho rahi hai.",
              "Now there is talk of paying only {offered}."),
            V("{offered} कहा, नहीं, सॉरी, उससे भी कम बताया गया था।",
              "{offered} kaha, nahin, sorry, usse bhi kam bataaya gaya tha.",
              "{offered} was said — no, sorry, even less had been quoted."),
        ),
        OPT(
            V("उतारते समय ही फ़ोटो खींच ली थीं।",
              "Utaarte samay hi photo kheench li theen.",
              "Photographs were taken at the time of unloading."),
            V("आपके आदमी ने भी देखा था, उसने माना भी।",
              "Aapke aadmi ne bhi dekha tha, usne maana bhi.",
              "Your man saw it too, and admitted it."),
        ),
        L(
            V("पैकिंग आपके ही लोगों ने की थी, हमने कुछ नहीं छुआ।",
              "Packing aapke hi logon ne ki thi, humne kuch nahin chhua.",
              "The packing was done by your own people; we touched nothing."),
            V("न सामान ज़्यादा था, न कुछ छिपाया गया था।",
              "Na saamaan zyaada tha, na kuch chhupaaya gaya tha.",
              "The goods were not excessive, and nothing was concealed."),
        ),
        OPT(
            V("{locality} से नई जगह तक मुश्किल से दस किलोमीटर था।",
              "{locality} se nayi jagah tak mushkil se das kilometre tha.",
              "It was barely ten kilometres from {locality} to the new place."),
            V("इतने में इतना नुक़सान नहीं होना चाहिए था।",
              "Itne mein itna nuksaan nahin hona chaahiye tha.",
              "In that distance there should not have been such damage."),
        ),
        OPT(
            V("{weeks} हफ़्ते से मेल भेज {g_raha} हूँ।",
              "{weeks} hafte se mail bhej {g_raha} hoon.",
              "I have been sending emails for {weeks} weeks."),
            V("{company} से कोई सीधा जवाब नहीं आता।",
              "{company} se koi seedha jawaab nahin aata.",
              "No straight answer comes from {company}."),
        ),
        OPT(
            V("अगर मरम्मत करवा दीजिए, तो भी चल जाएगा।",
              "Agar marammat karva dijiye, to bhi chal jaayega.",
              "If you get it repaired, that would do too."),
            V("{value} पूरा नहीं माँग {g_raha}, बस कुछ तो हो।",
              "{value} poora nahin maang {g_raha}, bas kuch to ho.",
              "I am not asking for the whole {value}; just something."),
        ),
        L(
            V("अगर {days} दिन में फ़ैसला नहीं हुआ, तो मैं मंच जा {g_jaunga}।",
              "Agar {days} din mein faisla nahin hua, to main manch ja {g_jaunga}.",
              "If no decision comes within {days} days, I will go to the forum."),
            V("अगर {value} के हिसाब से कुछ बन जाए, तो बात यहीं ख़त्म।",
              "Agar {value} ke hisaab se kuch ban jaaye, to baat yahin khatm.",
              "If something is worked out against {value}, the matter ends here."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki {ref} par kya tay hua.",
              "Please tell me on {phone} what has been settled on {ref}."),
            V("फ़ैसला होते ही {phone} पर ख़बर कर दीजिए।",
              "Faisla hote hi {phone} par khabar kar dijiye.",
              "As soon as a decision is made, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_acinstall, sc_borewell, sc_welding, sc_movers2]
