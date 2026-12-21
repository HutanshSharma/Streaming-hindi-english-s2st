# Online orders, second set: refunds, wrong items, EMI, replacements, invoices.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_refund_delay(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    amt = rng.choice([2400, 4800, 8600, 14000])
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), bank=S.pick(rng, E.BANK),
        gadget=S.pick(rng, E.GADGET), city=S.pick(rng, E.CITY),
        amount=rupees(amt), wrong=rupees(amt - rng.choice([200, 500, 900])),
        order=S.alpha_code(rng, 2, 9, [2, 4, 5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 8)),
        days=small(rng.choice([5, 7, 10, 15])), **g)


sc_refund_delay = Scenario(
    "refund_delay", "A refund promised after a return that has not arrived",
    ["amounts", "organisations", "digits", "dates", "negation", "self-correction"],
    b_refund_delay,
    [
        L(
            V("{greet}, {name} {g_bol}, एक रिफ़ंड अब तक नहीं आया।",
              "{greet}, {name} {g_bol}, ek refund ab tak nahin aaya.",
              "{greet}, this is {name}; a refund has still not come."),
            V("{greet}, मैं {name} {g_bol} {city} से, ऑर्डर {order} है।",
              "{greet}, main {name} {g_bol} {city} se, order {order} hai.",
              "{greet}, this is {name} from {city}; the order is {order}."),
            V("{d1} को सामान वापस कर {g_chuka} हूँ, {amount} लौटने थे।",
              "{d1} ko saamaan waapas kar {g_chuka} hoon, {amount} lautne the.",
              "I returned the item on {d1}, and {amount} was to come back."),
            V("{name} {g_bol}, {weeks} हफ़्ते हो गए, पैसा नहीं आया।",
              "{name} {g_bol}, {weeks} hafte ho gaye, paisa nahin aaya.",
              "This is {name}; {weeks} weeks have passed and the money has not come."),
        ),
        L(
            V("ऑर्डर संख्या {order} है और रक़म {amount} की है।",
              "Order sankhya {order} hai aur rakam {amount} ki hai.",
              "The order number is {order} and the amount is {amount}."),
            V("{gadget} {d1} को ही उठा लिया गया था, रसीद भी मिली।",
              "{gadget} {d1} ko hi utha liya gaya tha, raseed bhi mili.",
              "The {gadget} was collected on {d1} itself, and I got a receipt."),
        ),
        L(
            V("ऐप पर रिफ़ंड पूरा हुआ दिख रहा है, पर खाते में नहीं आया।",
              "App par refund poora hua dikh raha hai, par khaate mein nahin aaya.",
              "The app shows the refund as complete, but it has not come into the account."),
            V("{wrong} दिखा था, नहीं, सॉरी, {amount} लिखा है।",
              "{wrong} dikha tha, nahin, sorry, {amount} likha hai.",
              "{wrong} was showing — no, sorry, it says {amount}."),
        ),
        OPT(
            V("{bank} से भी पूछ {g_chuka} हूँ, उन्हें कुछ नहीं मिला।",
              "{bank} se bhi poochh {g_chuka} hoon, unhen kuch nahin mila.",
              "I have asked {bank} as well, and they have received nothing."),
            V("उन्होंने कहा कि भेजने वाले से ही पूछना होगा।",
              "Unhone kaha ki bhejne waale se hi poochhna hoga.",
              "They said I would have to ask the sender."),
        ),
        L(
            V("मैंने न सामान ख़राब किया, न डिब्बा फेंका।",
              "Maine na saamaan kharaab kiya, na dibba phenka.",
              "I did not damage the item, nor throw away the box."),
            V("{order} पर वापसी समय के अंदर ही की थी।",
              "{order} par waapsi samay ke andar hi ki thi.",
              "The return on {order} was made well within the time allowed."),
        ),
        OPT(
            V("{shop} के ऐप पर तीन बार शिकायत दर्ज की।",
              "{shop} ke app par teen baar shikaayat darj ki.",
              "I registered a complaint three times on the {shop} app."),
            V("हर बार नई संख्या मिलती है, जवाब कोई नहीं।",
              "Har baar nayi sankhya milti hai, jawaab koi nahin.",
              "Each time I get a new number, and no answer."),
        ),
        OPT(
            V("{amount} मेरे लिए छोटी रक़म नहीं है।",
              "{amount} mere liye chhoti rakam nahin hai.",
              "{amount} is not a small sum for me."),
            V("उसी पैसे से दूसरा सामान लेना था।",
              "Usi paise se doosra saamaan lena tha.",
              "I was to buy something else with that very money."),
        ),
        OPT(
            V("अगर खाते का विवरण चाहिए, तो {phone} पर बता दीजिए।",
              "Agar khaate ka vivaran chaahiye, to {phone} par bata dijiye.",
              "If account details are needed, tell me on {phone}."),
            V("रसीद की कॉपी भी भेज {g_sakta}।",
              "Raseed ki copy bhi bhej {g_sakta}.",
              "I can send a copy of the receipt as well."),
        ),
        L(
            V("अगर {days} दिन में {amount} नहीं आए, तो मैं उपभोक्ता मंच जा {g_jaunga}।",
              "Agar {days} din mein {amount} nahin aaye, to main upbhokta manch ja {g_jaunga}.",
              "If {amount} does not come within {days} days, I will go to the consumer forum."),
            V("अगर {d2} तक पैसा आ जाए, तो बात यहीं ख़त्म हो जाएगी।",
              "Agar {d2} tak paisa aa jaaye, to baat yahin khatm ho jaayegi.",
              "If the money comes by {d2}, the matter will end here."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {order} का पैसा कहाँ है।",
              "Kripya {phone} par bata dijiye ki {order} ka paisa kahaan hai.",
              "Please tell me on {phone} where the money for {order} is."),
            V("पैसा भेजते ही {phone} पर ख़बर कर दीजिए।",
              "Paisa bhejte hi {phone} par khabar kar dijiye.",
              "As soon as the money is sent, let me know on {phone}."),
        ),
    ])


def b_wrong_item(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 14)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), appliance=S.pick(rng, E.APPLIANCE),
        gadget=S.pick(rng, E.GADGET), locality=S.pick(rng, E.LOCALITY),
        price=rupees(rng.choice([1800, 3400, 6200, 9800])),
        order=S.alpha_code(rng, 2, 9, [2, 4, 5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([2, 3, 5, 7])),
        tries=small(rng.choice([2, 3, 4])), **g)


sc_wrong_item = Scenario(
    "wrong_item", "A completely different item delivered against an order",
    ["products", "amounts", "organisations", "digits", "negation", "condition"],
    b_wrong_item,
    [
        L(
            V("{greet}, {name} {g_bol}, ऑर्डर में ग़लत सामान आ गया है।",
              "{greet}, {name} {g_bol}, order mein galat saamaan aa gaya hai.",
              "{greet}, this is {name}; the wrong item has come against an order."),
            V("{greet}, मैं {name} {g_bol} {locality} से, ऑर्डर {order} है।",
              "{greet}, main {name} {g_bol} {locality} se, order {order} hai.",
              "{greet}, this is {name} from {locality}; the order is {order}."),
            V("मैंने {appliance} मँगवाया था, आया {gadget} है।",
              "Maine {appliance} mangvaaya tha, aaya {gadget} hai.",
              "I had ordered an {appliance}, and a {gadget} has come."),
            V("{name} {g_bol}, {price} का भुगतान पहले ही हो चुका है।",
              "{name} {g_bol}, {price} ka bhugtaan pehle hi ho chuka hai.",
              "This is {name}; {price} has already been paid."),
        ),
        L(
            V("ऑर्डर संख्या {order} है और {price} दिए जा चुके हैं।",
              "Order sankhya {order} hai aur {price} diye ja chuke hain.",
              "The order number is {order} and {price} has been paid."),
            V("{d1} को डिलीवरी हुई थी, उसी दिन खोलकर देखा था।",
              "{d1} ko delivery hui thi, usi din kholkar dekha tha.",
              "Delivery was on {d1}, and I opened and checked it the same day."),
        ),
        L(
            V("डिब्बे पर {appliance} लिखा है, अंदर {gadget} निकला।",
              "Dibbe par {appliance} likha hai, andar {gadget} nikla.",
              "The box says {appliance}, and a {gadget} came out of it."),
            V("दोनों की क़ीमत में भी बहुत फ़र्क़ है।",
              "Donon ki keemat mein bhi bahut fark hai.",
              "There is a large difference in the price of the two as well."),
        ),
        OPT(
            V("{tries} बार ऐप पर वापसी की कोशिश की, हर बार रद्द हो गई।",
              "{tries} baar app par waapsi ki koshish ki, har baar radd ho gayi.",
              "I tried the return on the app {tries} times, and each time it was cancelled."),
            V("कारण में लिखा आता है कि सामान मेल नहीं खाता।",
              "Kaaran mein likha aata hai ki saamaan mel nahin khaata.",
              "The reason given is that the item does not match."),
        ),
        L(
            V("मैंने न डिब्बा फाड़ा, न सामान इस्तेमाल किया।",
              "Maine na dibba phaada, na saamaan istemaal kiya.",
              "I did not tear the box, nor use the item."),
            V("{order} पर जो दिखा था, वही मँगवाया था।",
              "{order} par jo dikha tha, wahi mangvaaya tha.",
              "What was shown on {order} is exactly what I ordered."),
        ),
        OPT(
            V("{shop} के नंबर पर फ़ोन किया, कोई नहीं उठाता।",
              "{shop} ke number par phone kiya, koi nahin uthaata.",
              "I rang the {shop} number and nobody picks up."),
            V("ऐप पर भी सिर्फ़ संदेश आते हैं, बात नहीं होती।",
              "App par bhi sirf sandesh aate hain, baat nahin hoti.",
              "On the app too only messages come; there is no conversation."),
        ),
        OPT(
            V("{appliance} {d2} तक चाहिए, घर में ज़रूरत है।",
              "{appliance} {d2} tak chaahiye, ghar mein zaroorat hai.",
              "The {appliance} is needed by {d2}; it is needed at home."),
            V("{gadget} का मेरे यहाँ कोई काम नहीं है।",
              "{gadget} ka mere yahaan koi kaam nahin hai.",
              "The {gadget} is of no use to me at all."),
        ),
        OPT(
            V("या तो सही सामान भेज दीजिए, या {price} लौटा दीजिए।",
              "Ya to sahi saamaan bhej dijiye, ya {price} lauta dijiye.",
              "Either send the right item, or return {price}."),
            V("मुझे दोनों में से कुछ भी मंज़ूर है।",
              "Mujhe donon mein se kuch bhi manzoor hai.",
              "Either is acceptable to me."),
        ),
        L(
            V("अगर {days} दिन में कोई लेने नहीं आया, तो मैं शिकायत कर {g_dunga}।",
              "Agar {days} din mein koi lene nahin aaya, to main shikaayat kar {g_dunga}.",
              "If nobody comes to collect it within {days} days, I will complain."),
            V("अगर {appliance} {d2} तक आ जाए, तो मैं {gadget} लौटा {g_dunga}।",
              "Agar {appliance} {d2} tak aa jaaye, to main {gadget} lauta {g_dunga}.",
              "If the {appliance} comes by {d2}, I will return the {gadget}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {order} पर क्या करेंगे।",
              "Kripya {phone} par bata dijiye ki {order} par kya karenge.",
              "Please tell me on {phone} what you will do about {order}."),
            V("आदमी भेजने से पहले {phone} पर कॉल कर दीजिए।",
              "Aadmi bhejne se pehle {phone} par call kar dijiye.",
              "Before sending a man, give me a call on {phone}."),
        ),
    ])


def b_emi(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), bank=S.pick(rng, E.BANK),
        appliance=S.pick(rng, E.APPLIANCE), city=S.pick(rng, E.CITY),
        price=rupees(rng.choice([28000, 42000, 56000, 72000])),
        instal=rupees(rng.choice([2400, 3600, 4800, 6200])),
        fine=rupees(rng.choice([300, 500, 750])),
        months=small(rng.choice([6, 9, 12, 18])),
        order=S.alpha_code(rng, 2, 9, [2, 4, 5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([5, 7, 10])), **g)


sc_emi = Scenario(
    "purchase_emi", "An instalment plan charging more than was shown",
    ["amounts", "numbers", "organisations", "digits", "negation", "condition"],
    b_emi,
    [
        L(
            V("{greet}, {name} {g_bol}, किस्तों के हिसाब में गड़बड़ है।",
              "{greet}, {name} {g_bol}, kiston ke hisaab mein gadbad hai.",
              "{greet}, this is {name}; there is an error in the instalment account."),
            V("{greet}, मैं {name} {g_bol} {city} से, ऑर्डर {order} है।",
              "{greet}, main {name} {g_bol} {city} se, order {order} hai.",
              "{greet}, this is {name} from {city}; the order is {order}."),
            V("{d1} को {appliance} {months} किस्तों पर लिया था।",
              "{d1} ko {appliance} {months} kiston par liya tha.",
              "On {d1} I bought an {appliance} on {months} instalments."),
            V("{name} {g_bol}, किस्त {instal} की बताई गई थी।",
              "{name} {g_bol}, kist {instal} ki bataayi gayi thi.",
              "This is {name}; the instalment was quoted at {instal}."),
        ),
        L(
            V("ऑर्डर संख्या {order} है और क़ीमत {price} थी।",
              "Order sankhya {order} hai aur keemat {price} thi.",
              "The order number is {order} and the price was {price}."),
            V("{months} किस्तों में बाँटा था, हर किस्त {instal} की।",
              "{months} kiston mein baanta tha, har kist {instal} ki.",
              "It was split into {months} instalments, each of {instal}."),
        ),
        L(
            V("{bank} के खाते से हर महीने ज़्यादा कट रहा है।",
              "{bank} ke khaate se har mahine zyaada kat raha hai.",
              "More than that is being deducted from the {bank} account each month."),
            V("ऊपर से {fine} का शुल्क भी जुड़ गया है।",
              "Oopar se {fine} ka shulk bhi jud gaya hai.",
              "On top of that a charge of {fine} has been added."),
        ),
        OPT(
            V("{shop} पर बिना ब्याज की बात कही गई थी।",
              "{shop} par bina byaaj ki baat kahi gayi thi.",
              "At {shop} I was told it would be interest-free."),
            V("काग़ज़ पर भी {instal} ही लिखा हुआ है।",
              "Kaagaz par bhi {instal} hi likha hua hai.",
              "The paper too says {instal}."),
        ),
        L(
            V("मैंने न कोई किस्त छोड़ी, न खाते में पैसा कम रखा।",
              "Maine na koi kist chhodi, na khaate mein paisa kam rakha.",
              "I have not missed an instalment, nor let the balance run short."),
            V("{order} पर जो शर्तें थीं, मैंने सब मानी हैं।",
              "{order} par jo sharten theen, maine sab maani hain.",
              "I have kept every condition that was on {order}."),
        ),
        OPT(
            V("{bank} कहता है कि दुकान ने ही ऐसा भेजा है।",
              "{bank} kehta hai ki dukaan ne hi aisa bheja hai.",
              "{bank} says the shop sent it that way."),
            V("दुकान कहती है कि बैंक का मामला है।",
              "Dukaan kehti hai ki bank ka maamla hai.",
              "The shop says it is the bank's matter."),
        ),
        OPT(
            V("{months} महीने में कुल कितना बनेगा, यह भी बता दीजिए।",
              "{months} mahine mein kul kitna banega, yah bhi bata dijiye.",
              "Do also tell me what it will come to in all over {months} months."),
            V("{price} से ज़्यादा देने को मैं राज़ी नहीं था।",
              "{price} se zyaada dene ko main raazi nahin tha.",
              "I had not agreed to pay more than {price}."),
        ),
        OPT(
            V("अगर किस्त {instal} पर आ जाए, तो मैं जारी रख {g_lunga}।",
              "Agar kist {instal} par aa jaaye, to main jaari rakh {g_lunga}.",
              "If the instalment comes down to {instal}, I will carry on."),
            V("वरना एक साथ चुकाकर बंद करवा {g_dunga}।",
              "Varna ek saath chukaakar band karva {g_dunga}.",
              "Otherwise I will pay it off at once and close it."),
        ),
        L(
            V("अगर {days} दिन में हिसाब ठीक नहीं हुआ, तो मैं शिकायत कर {g_dunga}।",
              "Agar {days} din mein hisaab theek nahin hua, to main shikaayat kar {g_dunga}.",
              "If the account is not corrected within {days} days, I will complain."),
            V("अगर {fine} हट जाए, तो {d2} को अगली किस्त दे {g_dunga}।",
              "Agar {fine} hat jaaye, to {d2} ko agli kist de {g_dunga}.",
              "If {fine} is removed, I will pay the next instalment on {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {order} पर क्या हिसाब बना।",
              "Kripya {phone} par bata dijiye ki {order} par kya hisaab bana.",
              "Please tell me on {phone} what account has been worked out on {order}."),
            V("सुधार होते ही {phone} पर ख़बर कर दीजिए।",
              "Sudhaar hote hi {phone} par khabar kar dijiye.",
              "As soon as it is corrected, let me know on {phone}."),
        ),
    ])


def b_invoice_gst(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 28)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), company=S.pick(rng, E.COMPANY),
        appliance=S.pick(rng, E.APPLIANCE), city=S.pick(rng, E.CITY),
        price=rupees(rng.choice([18000, 32000, 48000, 65000])),
        rate=percent(rng.choice([12, 18, 28])),
        order=S.alpha_code(rng, 2, 9, [2, 4, 5], style=st),
        gstin=S.alpha_code(rng, 2, 8, [2, 4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 7)),
        days=small(rng.choice([5, 7, 10])), **g)


sc_invoice_gst = Scenario(
    "business_invoice", "A purchase invoice issued without the business details",
    ["organisations", "amounts", "digits", "numbers", "negation", "condition"],
    b_invoice_gst,
    [
        L(
            V("{greet}, {name} {g_bol}, बिल में कंपनी का नाम नहीं चढ़ा।",
              "{greet}, {name} {g_bol}, bill mein company ka naam nahin chadha.",
              "{greet}, this is {name}; the company name has not gone on the invoice."),
            V("{greet}, मैं {name} {g_bol} {city} से, ऑर्डर {order} है।",
              "{greet}, main {name} {g_bol} {city} se, order {order} hai.",
              "{greet}, this is {name} from {city}; the order is {order}."),
            V("{d1} को {appliance} दफ़्तर के लिए लिया था।",
              "{d1} ko {appliance} daftar ke liye liya tha.",
              "On {d1} I bought an {appliance} for the office."),
            V("{name} {g_bol}, बिल पर {gstin} दर्ज होना चाहिए था।",
              "{name} {g_bol}, bill par {gstin} darj hona chaahiye tha.",
              "This is {name}; {gstin} should have been recorded on the invoice."),
        ),
        L(
            V("ऑर्डर संख्या {order} है और क़ीमत {price} है।",
              "Order sankhya {order} hai aur keemat {price} hai.",
              "The order number is {order} and the price is {price}."),
            V("{gstin} ऑर्डर देते समय ही भर दिया था।",
              "{gstin} order dete samay hi bhar diya tha.",
              "{gstin} was filled in at the time of ordering itself."),
        ),
        L(
            V("बिल पर {rate} कर तो लगा है, पर नाम मेरा निजी है।",
              "Bill par {rate} kar to laga hai, par naam mera niji hai.",
              "The invoice does charge tax at {rate}, but the name is my personal one."),
            V("{company} के नाम से बिल चाहिए, तभी हिसाब में चढ़ेगा।",
              "{company} ke naam se bill chaahiye, tabhi hisaab mein chadhega.",
              "I need the invoice in {company}'s name, or it cannot go into the books."),
        ),
        OPT(
            V("{weeks} हफ़्ते से ऐप पर अनुरोध डाल {g_raha} हूँ।",
              "{weeks} hafte se app par anurodh daal {g_raha} hoon.",
              "For {weeks} weeks I have been putting in a request on the app."),
            V("हर बार कह दिया जाता है कि बिल बदला नहीं जा सकता।",
              "Har baar kah diya jaata hai ki bill badla nahin ja sakta.",
              "Every time I am told the invoice cannot be changed."),
        ),
        L(
            V("मैंने न सामान लौटाया, न ऑर्डर में कुछ बदला।",
              "Maine na saamaan lautaaya, na order mein kuch badla.",
              "I did not return the item, nor change anything in the order."),
            V("{order} पर पहले दिन से ही {gstin} दर्ज है।",
              "{order} par pehle din se hi {gstin} darj hai.",
              "{gstin} has been recorded on {order} from the very first day."),
        ),
        OPT(
            V("कर का हिसाब {d2} तक भरना है, उसके बाद दावा नहीं चलेगा।",
              "Kar ka hisaab {d2} tak bharna hai, uske baad daava nahin chalega.",
              "The tax return has to be filed by {d2}, after which no claim will stand."),
            V("{price} पर {rate} का कर अच्छी-ख़ासी रक़म बनती है।",
              "{price} par {rate} ka kar achchhi-khaasi rakam banti hai.",
              "The tax at {rate} on {price} comes to a sizeable sum."),
        ),
        OPT(
            V("{shop} से भी बात की, वे ऐप पर भेज देते हैं।",
              "{shop} se bhi baat ki, we app par bhej dete hain.",
              "I spoke to {shop} as well, and they send me back to the app."),
            V("ऐप वाले दुकान का नाम लेते हैं, चक्कर चलता रहता है।",
              "App waale dukaan ka naam lete hain, chakkar chalta rehta hai.",
              "The app side names the shop, and the circle goes on."),
        ),
        OPT(
            V("अगर नया बिल बन सकता है, तो {phone} पर भेज दीजिए।",
              "Agar naya bill ban sakta hai, to {phone} par bhej dijiye.",
              "If a fresh invoice can be made, send it to {phone}."),
            V("पुराना रद्द करवा दीजिए, मुझे कोई आपत्ति नहीं।",
              "Puraana radd karva dijiye, mujhe koi aapatti nahin.",
              "Have the old one cancelled; I have no objection."),
        ),
        L(
            V("अगर {days} दिन में बिल नहीं बदला, तो {d2} निकल जाएगी।",
              "Agar {days} din mein bill nahin badla, to {d2} nikal jaayegi.",
              "If the invoice is not changed within {days} days, {d2} will go past."),
            V("अगर {gstin} चढ़ जाए, तो मुझे और कुछ नहीं चाहिए।",
              "Agar {gstin} chadh jaaye, to mujhe aur kuch nahin chaahiye.",
              "If {gstin} goes on, I need nothing more."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {order} पर क्या हो सकता है।",
              "Kripya {phone} par bata dijiye ki {order} par kya ho sakta hai.",
              "Please tell me on {phone} what can be done about {order}."),
            V("बिल बनते ही {phone} पर भिजवा दीजिए।",
              "Bill bante hi {phone} par bhijva dijiye.",
              "As soon as the invoice is made, send it to {phone}."),
        ),
    ])


SCENARIOS = [sc_refund_delay, sc_wrong_item, sc_emi, sc_invoice_gst]
