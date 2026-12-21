# Online orders, third set: grocery subscriptions, gift cards, seller disputes.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_grocery(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 15)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), apartment=S.pick(rng, E.APARTMENT),
        locality=S.pick(rng, E.LOCALITY), dish=S.pick(rng, E.DISH),
        total=rupees(rng.choice([1800, 2600, 3800, 5200])),
        missing=rupees(rng.choice([400, 700, 1100])),
        items=small(rng.choice([14, 20, 28, 35])),
        short=small(rng.choice([3, 4, 6])),
        order=S.alpha_code(rng, 2, 8, [2, 4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([6, 7, 8]), rng.choice([0, 30]), "shaam"),
        days=small(rng.choice([2, 3, 5])), **g)


sc_grocery = Scenario(
    "grocery_short", "A grocery order delivered with items missing",
    ["amounts", "numbers", "times", "digits", "negation", "self-correction"],
    b_grocery,
    [
        L(
            V("{greet}, {name} {g_bol}, राशन के ऑर्डर में सामान कम आया है।",
              "{greet}, {name} {g_bol}, raashan ke order mein saamaan kam aaya hai.",
              "{greet}, this is {name}; items are missing from a grocery order."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, ऑर्डर {order} है।",
              "{greet}, main {name} {g_bol} {apartment} se, order {order} hai.",
              "{greet}, this is {name} from {apartment}; the order is {order}."),
            V("{d1} को {time} पर डिलीवरी हुई थी, {items} चीज़ें थीं।",
              "{d1} ko {time} par delivery hui thi, {items} cheezen theen.",
              "Delivery was at {time} on {d1}, with {items} items."),
            V("{name} {g_bol}, उनमें से {short} चीज़ें नहीं आईं।",
              "{name} {g_bol}, unmein se {short} cheezen nahin aayin.",
              "This is {name}; {short} of them did not come."),
        ),
        L(
            V("ऑर्डर संख्या {order} है और कुल {total} का भुगतान हुआ था।",
              "Order sankhya {order} hai aur kul {total} ka bhugtaan hua tha.",
              "The order number is {order} and {total} was paid in all."),
            V("न आई चीज़ों का हिसाब क़रीब {missing} बनता है।",
              "Na aayi cheezon ka hisaab kareeb {missing} banta hai.",
              "The items that did not come work out to about {missing}."),
        ),
        L(
            V("पर्ची पर {items} लिखी थीं, डिब्बे में कम निकलीं।",
              "Parchi par {items} likhi theen, dibbe mein kam nikleen.",
              "The slip said {items}, and fewer came out of the bag."),
            V("{missing} बनता है, नहीं, सॉरी, उससे थोड़ा ज़्यादा बनता है।",
              "{missing} banta hai, nahin, sorry, usse thoda zyaada banta hai.",
              "It comes to {missing} — no, sorry, slightly more than that."),
        ),
        OPT(
            V("{d2} को घर में मेहमान आ रहे हैं, {dish} बनाना था।",
              "{d2} ko ghar mein mehmaan aa rahe hain, {dish} banaana tha.",
              "Guests are coming on {d2}, and {dish} was to be made."),
            V("अब वह सामान बाज़ार से लाना पड़ेगा।",
              "Ab wah saamaan baazaar se laana padega.",
              "Now those things will have to be bought from the market."),
        ),
        L(
            V("डिलीवरी वाले के सामने ही डिब्बा खोला था।",
              "Delivery waale ke saamne hi dibba khola tha.",
              "The bag was opened in front of the delivery man."),
            V("न कुछ निकाला गया, न कुछ गिरा।",
              "Na kuch nikaala gaya, na kuch gira.",
              "Nothing was taken out and nothing fell."),
        ),
        OPT(
            V("ऐप पर शिकायत डाली, पर कुछ नहीं हुआ।",
              "App par shikaayat daali, par kuch nahin hua.",
              "I put a complaint on the app, and nothing happened."),
            V("हर बार लिखा आता है कि ऑर्डर पूरा डिलीवर हुआ।",
              "Har baar likha aata hai ki order poora deliver hua.",
              "Every time it says the order was delivered in full."),
        ),
        OPT(
            V("{locality} में हर हफ़्ते यही ऑर्डर आता है।",
              "{locality} mein har hafte yahi order aata hai.",
              "This same order comes every week in {locality}."),
            V("पहले कभी ऐसा नहीं हुआ था।",
              "Pehle kabhi aisa nahin hua tha.",
              "This had never happened before."),
        ),
        OPT(
            V("या तो {short} चीज़ें भिजवा दीजिए, या {missing} लौटा दीजिए।",
              "Ya to {short} cheezen bhijva dijiye, ya {missing} lauta dijiye.",
              "Either send the {short} items, or return {missing}."),
            V("दोनों में से कुछ भी चलेगा, बस जल्दी हो।",
              "Donon mein se kuch bhi chalega, bas jaldi ho.",
              "Either will do, so long as it is quick."),
        ),
        L(
            V("अगर {days} दिन में कुछ नहीं हुआ, तो मैं ऑर्डर बंद करवा {g_dunga}।",
              "Agar {days} din mein kuch nahin hua, to main order band karva {g_dunga}.",
              "If nothing happens within {days} days, I will stop ordering."),
            V("अगर {missing} लौट जाए, तो बात यहीं ख़त्म हो जाएगी।",
              "Agar {missing} laut jaaye, to baat yahin khatm ho jaayegi.",
              "If {missing} is refunded, the matter will end here."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {order} पर क्या करेंगे।",
              "Kripya {phone} par bata dijiye ki {order} par kya karenge.",
              "Please tell me on {phone} what you will do about {order}."),
            V("भेजने से पहले {phone} पर ख़बर कर दीजिए।",
              "Bhejne se pehle {phone} par khabar kar dijiye.",
              "Before sending, let me know on {phone}."),
        ),
    ])


def b_giftcard(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), city=S.pick(rng, E.CITY),
        relation=S.pick(rng, E.RELATION_F),
        value=rupees(rng.choice([2000, 3000, 5000, 10000])),
        code=S.alpha_code(rng, 2, 10, [2, 5, 5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 7)),
        days=small(rng.choice([3, 5, 7])), **g)


sc_giftcard = Scenario(
    "gift_card", "A gift voucher that will not redeem",
    ["amounts", "organisations", "digits", "dates", "negation", "condition"],
    b_giftcard,
    [
        L(
            V("{greet}, {name} {g_bol}, एक उपहार वाउचर नहीं चल रहा।",
              "{greet}, {name} {g_bol}, ek uphaar voucher nahin chal raha.",
              "{greet}, this is {name}; a gift voucher is not working."),
            V("{greet}, मैं {name} {g_bol} {city} से, कोड {code} है।",
              "{greet}, main {name} {g_bol} {city} se, code {code} hai.",
              "{greet}, this is {name} from {city}; the code is {code}."),
            V("{d1} को {value} का वाउचर मिला था।",
              "{d1} ko {value} ka voucher mila tha.",
              "I received a voucher for {value} on {d1}."),
            V("{name} {g_bol}, डालने पर अमान्य बताया जाता है।",
              "{name} {g_bol}, daalne par amaany bataaya jaata hai.",
              "This is {name}; when entered, it is shown as invalid."),
        ),
        L(
            V("कोड {code} है और रक़म {value} की है।",
              "Code {code} hai aur rakam {value} ki hai.",
              "The code is {code} and the amount is {value}."),
            V("{d1} को ही मिला था, तब से कहीं इस्तेमाल नहीं किया।",
              "{d1} ko hi mila tha, tab se kahin istemaal nahin kiya.",
              "It came on {d1}, and has not been used anywhere since."),
        ),
        L(
            V("मेरी {relation} ने जन्मदिन पर भेजा था।",
              "Meri {relation} ne janmdin par bheja tha.",
              "My {relation} sent it for a birthday."),
            V("अब उन्हें क्या कहूँ, यही समझ नहीं आ रहा।",
              "Ab unhen kya kahoon, yahi samajh nahin aa raha.",
              "What to tell her now, I cannot think."),
        ),
        OPT(
            V("{shop} के काउंटर पर भी दिखाया था।",
              "{shop} ke counter par bhi dikhaaya tha.",
              "I showed it at the {shop} counter as well."),
            V("वहाँ कहा गया कि ऐप से ही चलेगा।",
              "Wahaan kaha gaya ki app se hi chalega.",
              "There I was told it only works through the app."),
        ),
        L(
            V("न मैंने कोड किसी को बताया, न कहीं और डाला।",
              "Na maine code kisi ko bataaya, na kahin aur daala.",
              "I did not tell the code to anybody, nor enter it anywhere else."),
            V("{code} आज भी मेरे पास सुरक्षित है।",
              "{code} aaj bhi mere paas surakshit hai.",
              "{code} is still safe with me."),
        ),
        OPT(
            V("{weeks} हफ़्ते से कोशिश कर {g_raha} हूँ।",
              "{weeks} hafte se koshish kar {g_raha} hoon.",
              "I have been trying for {weeks} weeks."),
            V("ऐप हर बार वही संदेश दिखाता है।",
              "App har baar wahi sandesh dikhaata hai.",
              "The app shows the same message every time."),
        ),
        OPT(
            V("अगर वाउचर की अवधि निकल गई है, तो वह भी बता दीजिए।",
              "Agar voucher ki avadhi nikal gayi hai, to wah bhi bata dijiye.",
              "If the voucher has expired, do tell me that."),
            V("पर {d1} को मिला था, इतनी जल्दी तो नहीं निकलनी चाहिए।",
              "Par {d1} ko mila tha, itni jaldi to nahin nikalni chaahiye.",
              "But it came on {d1}; it should not expire so soon."),
        ),
        OPT(
            V("{value} वापस नहीं चाहिए, बस वाउचर चल जाए।",
              "{value} waapas nahin chaahiye, bas voucher chal jaaye.",
              "I do not want {value} back; the voucher just needs to work."),
            V("नया कोड भेज दीजिए, तो भी चलेगा।",
              "Naya code bhej dijiye, to bhi chalega.",
              "Sending a new code would also do."),
        ),
        L(
            V("अगर {days} दिन में नहीं चला, तो मैं शिकायत दर्ज करवा {g_dunga}।",
              "Agar {days} din mein nahin chala, to main shikaayat darj karva {g_dunga}.",
              "If it does not work within {days} days, I will register a complaint."),
            V("अगर {d2} तक ठीक हो जाए, तो मैं उसी दिन इस्तेमाल कर {g_lunga}।",
              "Agar {d2} tak theek ho jaaye, to main usi din istemaal kar {g_lunga}.",
              "If it is fixed by {d2}, I will use it that very day."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {code} में क्या दिक़्क़त है।",
              "Kripya {phone} par bata dijiye ki {code} mein kya dikkat hai.",
              "Please tell me on {phone} what the problem with {code} is."),
            V("ठीक होते ही {phone} पर ख़बर कर दीजिए।",
              "Theek hote hi {phone} par khabar kar dijiye.",
              "As soon as it is fixed, let me know on {phone}."),
        ),
    ])


def b_seller(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), appliance=S.pick(rng, E.APPLIANCE),
        city=S.pick(rng, E.CITY),
        price=rupees(rng.choice([4200, 7800, 12500, 19000])),
        order=S.alpha_code(rng, 2, 9, [2, 4, 5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 8)),
        months=small(rng.choice([3, 6, 12])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_seller = Scenario(
    "seller_dispute", "A marketplace seller refusing a warranty claim",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_seller,
    [
        L(
            V("{greet}, {name} {g_bol}, विक्रेता वारंटी नहीं मान रहा।",
              "{greet}, {name} {g_bol}, vikreta warranty nahin maan raha.",
              "{greet}, this is {name}; the seller is not honouring the warranty."),
            V("{greet}, मैं {name} {g_bol} {city} से, ऑर्डर {order} है।",
              "{greet}, main {name} {g_bol} {city} se, order {order} hai.",
              "{greet}, this is {name} from {city}; the order is {order}."),
            V("{d1} को {appliance} लिया था, {price} दिए था।",
              "{d1} ko {appliance} liya tha, {price} diye the.",
              "I bought an {appliance} on {d1} and paid {price}."),
            V("{name} {g_bol}, {weeks} हफ़्ते में ही ख़राब हो गया।",
              "{name} {g_bol}, {weeks} hafte mein hi kharaab ho gaya.",
              "This is {name}; it broke down within {weeks} weeks."),
        ),
        L(
            V("ऑर्डर संख्या {order} है और {price} का भुगतान हो चुका है।",
              "Order sankhya {order} hai aur {price} ka bhugtaan ho chuka hai.",
              "The order number is {order} and {price} has been paid."),
            V("वारंटी {months} महीने की लिखी थी, अभी चालू है।",
              "Warranty {months} mahine ki likhi thi, abhi chaalu hai.",
              "The warranty was written as {months} months and is still running."),
        ),
        L(
            V("विक्रेता कहता है कि वारंटी उसकी नहीं, कंपनी की है।",
              "Vikreta kehta hai ki warranty uski nahin, company ki hai.",
              "The seller says the warranty is not his but the company's."),
            V("कंपनी कहती है कि बिल विक्रेता का है, वही देखेगा।",
              "Company kehti hai ki bill vikreta ka hai, wahi dekhega.",
              "The company says the bill is the seller's, so he must handle it."),
        ),
        OPT(
            V("{shop} के ऐप पर तीन बार शिकायत कर {g_chuka} हूँ।",
              "{shop} ke app par teen baar shikaayat kar {g_chuka} hoon.",
              "I have complained three times on the {shop} app."),
            V("हर बार मामला बंद कर दिया जाता है।",
              "Har baar maamla band kar diya jaata hai.",
              "Every time the case is simply closed."),
        ),
        L(
            V("न मैंने कुछ तोड़ा, न ग़लत तरीक़े से चलाया।",
              "Na maine kuch toda, na galat tareeke se chalaaya.",
              "I did not break anything, nor use it wrongly."),
            V("{order} पर जो शर्तें थीं, सब मानी हैं।",
              "{order} par jo sharten theen, sab maani hain.",
              "I have kept every condition that was on {order}."),
        ),
        OPT(
            V("डिब्बा और बिल, दोनों मेरे पास सुरक्षित हैं।",
              "Dibba aur bill, donon mere paas surakshit hain.",
              "I have both the box and the bill safe."),
            V("ज़रूरत पड़े तो {phone} पर भेज {g_sakta}।",
              "Zaroorat pade to {phone} par bhej {g_sakta}.",
              "If needed, I can send them to {phone}."),
        ),
        OPT(
            V("{appliance} घर में रोज़ काम आता था।",
              "{appliance} ghar mein roz kaam aata tha.",
              "The {appliance} was used at home every day."),
            V("{weeks} हफ़्ते से वैसे ही पड़ा है।",
              "{weeks} hafte se waise hi pada hai.",
              "It has been lying unused for {weeks} weeks."),
        ),
        OPT(
            V("या तो मरम्मत करवा दीजिए, या {price} लौटा दीजिए।",
              "Ya to marammat karva dijiye, ya {price} lauta dijiye.",
              "Either get it repaired, or return {price}."),
            V("मुझे दोनों में से कुछ भी मंज़ूर है।",
              "Mujhe donon mein se kuch bhi manzoor hai.",
              "Either is acceptable to me."),
        ),
        L(
            V("अगर {days} दिन में कुछ नहीं हुआ, तो मैं उपभोक्ता मंच जा {g_jaunga}।",
              "Agar {days} din mein kuch nahin hua, to main upbhokta manch ja {g_jaunga}.",
              "If nothing happens within {days} days, I will go to the consumer forum."),
            V("अगर {d2} तक मरम्मत हो जाए, तो बात यहीं ख़त्म।",
              "Agar {d2} tak marammat ho jaaye, to baat yahin khatm.",
              "If it is repaired by {d2}, the matter ends here."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {order} पर क्या फ़ैसला हुआ।",
              "Kripya {phone} par bata dijiye ki {order} par kya faisla hua.",
              "Please tell me on {phone} what has been decided on {order}."),
            V("फ़ैसला होते ही {phone} पर ख़बर कर दीजिए।",
              "Faisla hote hi {phone} par khabar kar dijiye.",
              "As soon as a decision is made, let me know on {phone}."),
        ),
    ])


def b_subscription(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), bank=S.pick(rng, E.BANK),
        city=S.pick(rng, E.CITY),
        monthly=rupees(rng.choice([199, 299, 499, 799])),
        total=rupees(rng.choice([1200, 2400, 3600])),
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        order=S.alpha_code(rng, 2, 7, [2, 3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.choice([4, 6, 9, 12])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_subscription = Scenario(
    "auto_renewal", "A subscription renewing itself after being cancelled",
    ["amounts", "organisations", "numbers", "digits", "negation", "condition"],
    b_subscription,
    [
        L(
            V("{greet}, {name} {g_bol}, एक सदस्यता अपने आप चल रही है।",
              "{greet}, {name} {g_bol}, ek sadasyata apne aap chal rahi hai.",
              "{greet}, this is {name}; a subscription keeps renewing itself."),
            V("{greet}, मैं {name} {g_bol} {city} से, खाता {acct} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, khaata {acct} mera hai.",
              "{greet}, this is {name} from {city}; account {acct} is mine."),
            V("{d1} को बंद करवा {g_chuka} था, फिर भी पैसा कट रहा है।",
              "{d1} ko band karva {g_chuka} tha, phir bhi paisa kat raha hai.",
              "I had it cancelled on {d1}, and still money is being deducted."),
            V("{name} {g_bol}, हर महीने {monthly} कट जाते हैं।",
              "{name} {g_bol}, har mahine {monthly} kat jaate hain.",
              "This is {name}; {monthly} is deducted every month."),
        ),
        L(
            V("खाता संख्या {acct} है और सदस्यता {order} पर थी।",
              "Khaata sankhya {acct} hai aur sadasyata {order} par thi.",
              "The account number is {acct} and the subscription was under {order}."),
            V("{months} महीने में कुल {total} कट चुके हैं।",
              "{months} mahine mein kul {total} kat chuke hain.",
              "{total} has been deducted in all over {months} months."),
        ),
        L(
            V("{d1} को ऐप से बंद किया था, पुष्टि भी मिली थी।",
              "{d1} ko app se band kiya tha, pushti bhi mili thi.",
              "I cancelled it through the app on {d1} and got a confirmation."),
            V("उसके बाद भी हर महीने कटौती होती रही।",
              "Uske baad bhi har mahine katauti hoti rahi.",
              "Even after that the deduction continued every month."),
        ),
        OPT(
            V("{bank} से भी रोकने को कहा था।",
              "{bank} se bhi rokne ko kaha tha.",
              "I asked {bank} to stop it as well."),
            V("वे कहते हैं कि कंपनी से ही बंद करवाना होगा।",
              "We kehte hain ki company se hi band karvaana hoga.",
              "They say it has to be stopped from the company's side."),
        ),
        L(
            V("न मैंने दोबारा शुरू किया, न कोई नई सदस्यता ली।",
              "Na maine dobaara shuru kiya, na koi nayi sadasyata li.",
              "I did not restart it, nor take any new subscription."),
            V("{order} के अलावा मेरे नाम पर कुछ नहीं है।",
              "{order} ke alaawa mere naam par kuch nahin hai.",
              "There is nothing in my name other than {order}."),
        ),
        OPT(
            V("ऐप पर अब सदस्यता दिखती ही नहीं।",
              "App par ab sadasyata dikhti hi nahin.",
              "The subscription does not even show on the app now."),
            V("फिर पैसा किस बात का कट रहा है?",
              "Phir paisa kis baat ka kat raha hai?",
              "Then what is the money being deducted for?"),
        ),
        OPT(
            V("{monthly} छोटी रक़म है, पर {months} महीने में बड़ी हो जाती है।",
              "{monthly} chhoti rakam hai, par {months} mahine mein badi ho jaati hai.",
              "{monthly} is small, but over {months} months it adds up."),
            V("इसीलिए अब ध्यान गया।",
              "Isiliye ab dhyaan gaya.",
              "That is why I noticed only now."),
        ),
        OPT(
            V("{total} लौटाना हो तो {acct} में भेज दीजिए।",
              "{total} lautaana ho to {acct} mein bhej dijiye.",
              "If {total} is to be refunded, send it to {acct}."),
            V("पर सबसे पहले कटौती बंद होनी चाहिए।",
              "Par sabse pehle katauti band honi chaahiye.",
              "But first of all the deduction must stop."),
        ),
        L(
            V("अगर {days} दिन में कटौती बंद नहीं हुई, तो मैं कार्ड ही बदलवा {g_dunga}।",
              "Agar {days} din mein katauti band nahin hui, to main card hi badalva {g_dunga}.",
              "If the deduction does not stop within {days} days, I will have the card changed."),
            V("अगर {total} वापस आ जाए, तो मुझे कोई शिकायत नहीं रहेगी।",
              "Agar {total} waapas aa jaaye, to mujhe koi shikaayat nahin rahegi.",
              "If {total} comes back, I will have no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {order} पर क्या हुआ।",
              "Kripya {phone} par bata dijiye ki {order} par kya hua.",
              "Please tell me on {phone} what has happened on {order}."),
            V("बंद होते ही {phone} पर मैसेज भिजवा दीजिए।",
              "Band hote hi {phone} par message bhijva dijiye.",
              "As soon as it is stopped, have a message sent to {phone}."),
        ),
    ])


SCENARIOS = [sc_grocery, sc_giftcard, sc_seller, sc_subscription]
