# Running a small shop: vendor payments, stock, shop rent, staff, e-way bills.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_vendor(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 50)
    amt = rng.choice([46000, 72000, 118000, 165000])
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), company=S.pick(rng, E.COMPANY),
        city=S.pick(rng, E.CITY),
        amount=rupees(amt), part=rupees(amt // 3),
        inv=S.alpha_code(rng, 2, 6, [2, 3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(2, 9)),
        days=small(rng.choice([7, 10, 15, 21])),
        rate=percent(rng.choice([18, 20, 24])), **g)


sc_vendor = Scenario(
    "vendor_payment", "Asking a buyer to clear an old supply bill",
    ["amounts", "organisations", "digits", "dates", "negation", "condition"],
    b_vendor,
    [
        L(
            V("{greet}, {name} {g_bol} {shop} से, एक पुराने बिल की बात है।",
              "{greet}, {name} {g_bol} {shop} se, ek puraane bill ki baat hai.",
              "{greet}, this is {name} from {shop}; this is about an old bill."),
            V("{greet}, मैं {name} {g_bol}, {company} को माल भेजा था।",
              "{greet}, main {name} {g_bol}, {company} ko maal bheja tha.",
              "{greet}, this is {name}; I had supplied goods to {company}."),
            V("बिल {inv} है, {d1} को भेजा था, अब तक पैसा नहीं आया।",
              "Bill {inv} hai, {d1} ko bheja tha, ab tak paisa nahin aaya.",
              "The bill is {inv}, sent on {d1}, and the money has still not come."),
            V("{name} {g_bol}, {months} महीने से {amount} बाक़ी पड़े हैं।",
              "{name} {g_bol}, {months} mahine se {amount} baaki pade hain.",
              "This is {name}; {amount} has been outstanding for {months} months."),
        ),
        L(
            V("बिल संख्या {inv} है और रक़म {amount} की है।",
              "Bill sankhya {inv} hai aur rakam {amount} ki hai.",
              "The bill number is {inv} and the amount is {amount}."),
            V("माल {d1} को ही पहुँच गया था, पावती भी मिली थी।",
              "Maal {d1} ko hi pahunch gaya tha, paavti bhi mili thi.",
              "The goods reached on {d1} itself, and I did get an acknowledgement."),
        ),
        L(
            V("{company} ने माल पर कोई शिकायत नहीं की थी।",
              "{company} ne maal par koi shikaayat nahin ki thi.",
              "{company} made no complaint about the goods."),
            V("गिनती और गुणवत्ता, दोनों वहीं जाँच ली गई थीं।",
              "Ginti aur gunvatta, donon wahin jaanch li gayi theen.",
              "Both the count and the quality were checked right there."),
        ),
        OPT(
            V("मुझे भी आगे {rate} कर जमा करना पड़ता है।",
              "Mujhe bhi aage {rate} kar jama karna padta hai.",
              "I in turn have to deposit tax at {rate}."),
            V("पैसा रुकने से मेरा अपना हिसाब बिगड़ रहा है।",
              "Paisa rukne se mera apna hisaab bigad raha hai.",
              "With the money held up, my own accounts are going wrong."),
        ),
        L(
            V("मैंने न माल देर से भेजा, न कोई शर्त तोड़ी।",
              "Maine na maal der se bheja, na koi shart todi.",
              "I did not send the goods late, nor break any condition."),
            V("{inv} में कोई रक़म बढ़ाकर नहीं लिखी गई।",
              "{inv} mein koi rakam badhaakar nahin likhi gayi.",
              "No amount has been inflated on {inv}."),
        ),
        OPT(
            V("{city} में सबका यही हाल है, पैसा समय पर नहीं मिलता।",
              "{city} mein sabka yahi haal hai, paisa samay par nahin milta.",
              "It is the same for everybody in {city}; money never comes on time."),
            V("हर बार कहा जाता है कि अगले हफ़्ते भेज देंगे।",
              "Har baar kaha jaata hai ki agle hafte bhej denge.",
              "Every time I am told it will be sent next week."),
        ),
        OPT(
            V("कम से कम {part} ही भिजवा दीजिए, बाक़ी बाद में।",
              "Kam se kam {part} hi bhijva dijiye, baaki baad mein.",
              "Send at least {part}, and the rest later."),
            V("उससे मेरा अगला ऑर्डर निकल जाएगा।",
              "Usse mera agla order nikal jaayega.",
              "That will see my next order through."),
        ),
        OPT(
            V("अगर {inv} दोबारा भेजना हो तो {phone} पर बता दीजिए।",
              "Agar {inv} dobaara bhejna ho to {phone} par bata dijiye.",
              "If {inv} needs to be sent again, tell me on {phone}."),
            V("बैंक का विवरण भी दोबारा भेज {g_sakta}।",
              "Bank ka vivaran bhi dobaara bhej {g_sakta}.",
              "I can send the bank details again as well."),
        ),
        L(
            V("अगर {days} दिन में {amount} नहीं आए, तो आगे माल नहीं भेज {g_dunga}।",
              "Agar {days} din mein {amount} nahin aaye, to aage maal nahin bhej {g_dunga}.",
              "If {amount} does not come within {days} days, I will send no more goods."),
            V("अगर {d2} तक भुगतान हो जाए, तो काम वैसे ही चलता रहेगा।",
              "Agar {d2} tak bhugtaan ho jaaye, to kaam waise hi chalta rahega.",
              "If payment is made by {d2}, business will carry on as before."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {inv} कब तक निपटेगा।",
              "Kripya {phone} par bata dijiye ki {inv} kab tak niptega.",
              "Please tell me on {phone} by when {inv} will be settled."),
            V("पैसा भेजते ही {phone} पर ख़बर कर दीजिए।",
              "Paisa bhejte hi {phone} par khabar kar dijiye.",
              "As soon as the money is sent, let me know on {phone}."),
        ),
    ])


def b_stock(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), company=S.pick(rng, E.COMPANY),
        appliance=S.pick(rng, E.APPLIANCE), city=S.pick(rng, E.CITY),
        pieces=small(rng.choice([30, 50, 75, 100])),
        rate=rupees(rng.choice([620, 880, 1250, 1750])),
        total=rupees(rng.choice([32000, 48000, 72000])),
        order=S.alpha_code(rng, 2, 6, [2, 3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([3, 5, 7])),
        discount=percent(rng.choice([4, 6, 8, 10])), **g)


sc_stock = Scenario(
    "stock_order", "Placing a festival stock order and settling the terms",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_stock,
    [
        L(
            V("{greet}, {name} {g_bol} {shop} से, एक ऑर्डर देना है।",
              "{greet}, {name} {g_bol} {shop} se, ek order dena hai.",
              "{greet}, this is {name} from {shop}; I want to place an order."),
            V("{greet}, मैं {name} {g_bol} {city} से, त्योहार का स्टॉक चाहिए।",
              "{greet}, main {name} {g_bol} {city} se, tyohaar ka stock chaahiye.",
              "{greet}, this is {name} from {city}; I need festival stock."),
            V("{pieces} नग {appliance} चाहिए, {d1} तक पहुँच जाने चाहिए।",
              "{pieces} nag {appliance} chaahiye, {d1} tak pahunch jaane chaahiye.",
              "I need {pieces} pieces of the {appliance}, to arrive by {d1}."),
            V("{name} {g_bol}, पिछली बार {rate} का भाव मिला था।",
              "{name} {g_bol}, pichhli baar {rate} ka bhaav mila tha.",
              "This is {name}; last time I got a rate of {rate}."),
        ),
        L(
            V("ऑर्डर {order} के नाम से डाल दीजिए, {pieces} नग का।",
              "Order {order} ke naam se daal dijiye, {pieces} nag ka.",
              "Please put the order under {order}, for {pieces} pieces."),
            V("भाव {rate} रहे तो कुल {total} बनेगा, यही हिसाब है?",
              "Bhaav {rate} rahe to kul {total} banega, yahi hisaab hai?",
              "At {rate} the total will be {total}; is that the reckoning?"),
        ),
        L(
            V("{discount} छूट पिछली बार मिली थी, इस बार भी मिलेगी?",
              "{discount} chhoot pichhli baar mili thi, is baar bhi milegi?",
              "{discount} discount was given last time; will it apply this time too?"),
            V("{company} से सीधे आएगा या गोदाम से भेजा जाएगा?",
              "{company} se seedha aayega ya godaam se bheja jaayega?",
              "Will it come directly from {company} or be sent from the warehouse?"),
        ),
        OPT(
            V("{d1} के बाद माल आया तो त्योहार निकल जाएगा।",
              "{d1} ke baad maal aaya to tyohaar nikal jaayega.",
              "If the goods come after {d1}, the festival will be over."),
            V("इस बार माँग ज़्यादा लग रही है, इसलिए पहले से बोल {g_raha} हूँ।",
              "Is baar maang zyaada lag rahi hai, isliye pehle se bol {g_raha} hoon.",
              "Demand looks higher this time, which is why I am asking in advance."),
        ),
        L(
            V("{pieces} से कम नहीं चाहिए, और न ही ज़्यादा भेजिएगा।",
              "{pieces} se kam nahin chaahiye, aur na hi zyaada bhejiyega.",
              "I do not want fewer than {pieces}, and please do not send more either."),
            V("न कोई टूटा नग चलेगा, न डिब्बा खुला हुआ।",
              "Na koi toota nag chalega, na dibba khula hua.",
              "No broken piece will do, and no opened carton."),
        ),
        OPT(
            V("भुगतान आधा अभी और आधा {d2} तक कर {g_dunga}।",
              "Bhugtaan aadha abhi aur aadha {d2} tak kar {g_dunga}.",
              "I will pay half now and half by {d2}."),
            V("पिछली बार का हिसाब पूरा चुका {g_chuka} हूँ।",
              "Pichhli baar ka hisaab poora chuka {g_chuka} hoon.",
              "I have cleared the last account in full."),
        ),
        OPT(
            V("बिल के साथ ई-वे बिल भी भिजवा दीजिए।",
              "Bill ke saath e-way bill bhi bhijva dijiye.",
              "Please send the e-way bill along with the invoice."),
            V("रास्ते में जाँच हो जाती है, काग़ज़ पूरे चाहिए।",
              "Raaste mein jaanch ho jaati hai, kaagaz poore chaahiye.",
              "There are checks on the way, so the papers must be complete."),
        ),
        OPT(
            V("{total} का भुगतान बैंक से ही करूँगा, नक़द नहीं।",
              "{total} ka bhugtaan bank se hi karoonga, nakad nahin.",
              "I will pay {total} through the bank, not in cash."),
            V("{shop} के खाते से ही जाएगा, वही नंबर दर्ज है।",
              "{shop} ke khaate se hi jaayega, wahi number darj hai.",
              "It will go from the {shop} account; that is the number on record."),
        ),
        L(
            V("अगर {days} दिन में माल नहीं चला, तो मुझे कहीं और से लेना पड़ेगा।",
              "Agar {days} din mein maal nahin chala, to mujhe kahin aur se lena padega.",
              "If the goods do not despatch within {days} days, I will have to buy elsewhere."),
            V("अगर {discount} मिल जाए, तो मैं ऑर्डर आज ही पक्का कर {g_dunga}।",
              "Agar {discount} mil jaaye, to main order aaj hi pakka kar {g_dunga}.",
              "If {discount} is given, I will confirm the order today itself."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {order} कब चलेगा।",
              "Kripya {phone} par bata dijiye ki {order} kab chalega.",
              "Please tell me on {phone} when {order} will despatch."),
            V("माल रवाना करते ही {phone} पर ख़बर कर दीजिए।",
              "Maal rawaana karte hi {phone} par khabar kar dijiye.",
              "As soon as the goods are despatched, let me know on {phone}."),
        ),
    ])


def b_shoprent(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 45)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), owner=S.person(rng),
        locality=S.pick(rng, E.LOCALITY), city=S.pick(rng, E.CITY),
        rent=rupees(rng.choice([14000, 20000, 28000, 40000])),
        hike=rupees(rng.choice([3000, 5000, 8000])),
        deposit=rupees(rng.choice([80000, 120000, 180000])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        years=small(rng.randrange(3, 14)),
        days=small(rng.choice([15, 21, 30])), **g)


sc_shoprent = Scenario(
    "shop_rent", "A shop rent raised sharply at renewal",
    ["amounts", "names", "places", "numbers", "negation", "self-correction"],
    b_shoprent,
    [
        L(
            V("{greet}, {name} {g_bol}, दुकान के किराए की बात करनी है।",
              "{greet}, {name} {g_bol}, dukaan ke kiraaye ki baat karni hai.",
              "{greet}, this is {name}; I want to talk about the shop rent."),
            V("{greet}, मैं {name} {g_bol} {locality} से, {shop} चलाता हूँ।",
              "{greet}, main {name} {g_bol} {locality} se, {shop} chalaata hoon.",
              "{greet}, this is {name} from {locality}; I run {shop}."),
            V("{owner} ने {d1} से {hike} और माँगा है।",
              "{owner} ne {d1} se {hike} aur maanga hai.",
              "{owner} has asked for {hike} more from {d1}."),
            V("{name} {g_bol}, {years} साल से यहीं दुकान है।",
              "{name} {g_bol}, {years} saal se yahin dukaan hai.",
              "This is {name}; the shop has been here for {years} years."),
        ),
        L(
            V("अभी किराया {rent} है और करारनामा {ref} पर है।",
              "Abhi kiraaya {rent} hai aur karaarnaama {ref} par hai.",
              "The rent is {rent} now and the agreement is under {ref}."),
            V("{deposit} जमानत के तौर पर पहले से जमा है।",
              "{deposit} zamaanat ke taur par pehle se jama hai.",
              "{deposit} is already lying as security."),
        ),
        L(
            V("{hike} की बढ़ोतरी एक साथ सँभालना मुश्किल है।",
              "{hike} ki badhotari ek saath sambhaalna mushkil hai.",
              "An increase of {hike} all at once is hard to manage."),
            V("{hike} कहा था, नहीं, सॉरी, उससे भी कुछ ज़्यादा माँगा है।",
              "{hike} kaha tha, nahin, sorry, usse bhi kuch zyaada maanga hai.",
              "{hike} was said — no, sorry, somewhat more than that has been asked."),
        ),
        OPT(
            V("{locality} में ग्राहकी पहले जैसी नहीं रही।",
              "{locality} mein graahaki pehle jaisi nahin rahi.",
              "Business in {locality} is not what it used to be."),
            V("ऑनलाइन की वजह से बिक्री आधी रह गई है।",
              "Online ki wajah se bikri aadhi reh gayi hai.",
              "Because of online selling, sales have halved."),
        ),
        L(
            V("मैंने न कभी किराया रोका, न दुकान को नुक़सान पहुँचाया।",
              "Maine na kabhi kiraaya roka, na dukaan ko nuksaan pahunchaaya.",
              "I have never withheld rent, nor damaged the shop."),
            V("{ref} की सारी शर्तें मैंने {years} साल निभाई हैं।",
              "{ref} ki saari sharten maine {years} saal nibhaai hain.",
              "I have kept every condition of {ref} for {years} years."),
        ),
        OPT(
            V("{owner} से बैठकर बात करना {g_chahta}, पर समय नहीं देते।",
              "{owner} se baithkar baat karna {g_chahta}, par samay nahin dete.",
              "I want to sit and talk with {owner}, but he gives no time."),
            V("फ़ोन पर ही सब तय कर देना चाहते हैं।",
              "Phone par hi sab tay kar dena chaahte hain.",
              "He wants to settle everything over the phone."),
        ),
        OPT(
            V("थोड़ी बढ़ोतरी मुझे मंज़ूर है, पर धीरे-धीरे हो।",
              "Thodi badhotari mujhe manzoor hai, par dheere-dheere ho.",
              "A small increase is acceptable to me, but gradually."),
            V("दो साल में बाँट दिया जाए तो सँभल जाएगा।",
              "Do saal mein baant diya jaaye to sambhal jaayega.",
              "If it is spread over two years, it will be manageable."),
        ),
        OPT(
            V("दुकान छोड़नी पड़ी तो {deposit} भी फँस जाएगा।",
              "Dukaan chhodni padi to {deposit} bhi phans jaayega.",
              "If I have to leave the shop, {deposit} will get stuck too."),
            V("{city} में दूसरी जगह इतनी आसानी से नहीं मिलती।",
              "{city} mein doosri jagah itni aasaani se nahin milti.",
              "Another place in {city} is not so easily found."),
        ),
        L(
            V("अगर {days} दिन में बात नहीं बनी, तो मुझे सोचना पड़ेगा।",
              "Agar {days} din mein baat nahin bani, to mujhe sochna padega.",
              "If this is not settled within {days} days, I will have to think it over."),
            V("अगर {d2} तक कुछ तय हो जाए, तो मैं करारनामा बढ़वा {g_lunga}।",
              "Agar {d2} tak kuch tay ho jaaye, to main karaarnaama badhva {g_lunga}.",
              "If something is settled by {d2}, I will have the agreement extended."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या हो सकता है।",
              "Kripya {phone} par bata dijiye ki {ref} par kya ho sakta hai.",
              "Please tell me on {phone} what can be done about {ref}."),
            V("{owner} से बात करके {phone} पर ख़बर कर दीजिए।",
              "{owner} se baat karke {phone} par khabar kar dijiye.",
              "Speak to {owner} and let me know on {phone}."),
        ),
    ])


def b_staff(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), locality=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY), job=S.pick(rng, E.JOB_TITLE),
        salary=rupees(rng.choice([12000, 16000, 21000, 28000])),
        advance=rupees(rng.choice([2000, 3000, 5000])),
        ref=S.numeric_code(rng, 5, [5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        start=clock(rng.choice([9, 10]), rng.choice([0, 30]), "subah"),
        end=clock(rng.choice([7, 8, 9]), rng.choice([0, 30]), "raat"),
        people=small(rng.choice([2, 3, 4])),
        days=small(rng.choice([5, 7, 10])), **g)


sc_staff = Scenario(
    "shop_staff", "Hiring a helper for a shop and fixing the terms",
    ["times", "amounts", "organisations", "numbers", "negation", "condition"],
    b_staff,
    [
        L(
            V("{greet}, {name} {g_bol} {shop} से, एक लड़का चाहिए काम के लिए।",
              "{greet}, {name} {g_bol} {shop} se, ek ladka chaahiye kaam ke liye.",
              "{greet}, this is {name} from {shop}; I need somebody for the work."),
            V("{greet}, मैं {name} {g_bol} {locality} से, {job} की ज़रूरत है।",
              "{greet}, main {name} {g_bol} {locality} se, {job} ki zaroorat hai.",
              "{greet}, this is {name} from {locality}; I need {job}."),
            V("{d1} से काम शुरू करवाना है, कोई मिल जाएगा?",
              "{d1} se kaam shuru karvaana hai, koi mil jaayega?",
              "The work has to start from {d1}; will somebody be available?"),
            V("{name} {g_bol}, महीने का {salary} दे {g_sakta}।",
              "{name} {g_bol}, maheene ka {salary} de {g_sakta}.",
              "This is {name}; I can pay {salary} a month."),
        ),
        L(
            V("काम {start} से {end} तक रहेगा, बीच में खाने की छुट्टी।",
              "Kaam {start} se {end} tak rahega, beech mein khaane ki chhutti.",
              "The work will be from {start} to {end}, with a break for food."),
            V("महीने का {salary} और त्योहार पर अलग से कुछ दे {g_dunga}।",
              "Maheene ka {salary} aur tyohaar par alag se kuch de {g_dunga}.",
              "{salary} a month, and something extra at festival time."),
        ),
        L(
            V("{shop} में अभी {people} लोग हैं, एक और चाहिए।",
              "{shop} mein abhi {people} log hain, ek aur chaahiye.",
              "There are {people} people at {shop} now, and one more is needed."),
            V("ग्राहक से बात करना और सामान रखना, यही काम है।",
              "Graahak se baat karna aur saamaan rakhna, yahi kaam hai.",
              "Talking to customers and stacking goods — that is the work."),
        ),
        OPT(
            V("पढ़ा-लिखा हो तो अच्छा, बिल बनाना मैं सिखा दूँगा।",
              "Padha-likha ho to achchha, bill banaana main sikha doonga.",
              "Educated would be good; I will teach him to make bills."),
            V("{locality} का ही हो तो आने-जाने में दिक़्क़त नहीं होगी।",
              "{locality} ka hi ho to aane-jaane mein dikkat nahin hogi.",
              "If he is from {locality} itself, travel will be no trouble."),
        ),
        L(
            V("न रात में रुकना है, न रविवार को आना है।",
              "Na raat mein rukna hai, na ravivaar ko aana hai.",
              "There is no staying at night, and no coming on Sunday."),
            V("{start} से पहले आने की कोई ज़रूरत नहीं है।",
              "{start} se pehle aane ki koi zaroorat nahin hai.",
              "There is no need to come before {start}."),
        ),
        OPT(
            V("{advance} पहले महीने दे {g_sakta}, अगर ज़रूरत हो।",
              "{advance} pehle mahine de {g_sakta}, agar zaroorat ho.",
              "I can give {advance} in the first month, if it is needed."),
            V("पहचान पत्र और पता, दोनों की कॉपी चाहिए होगी।",
              "Pehchaan patra aur pata, donon ki copy chaahiye hogi.",
              "A copy of both the identity card and the address will be needed."),
        ),
        OPT(
            V("{city} में अच्छे लोग मिलना अब मुश्किल हो गया है।",
              "{city} mein achchhe log milna ab mushkil ho gaya hai.",
              "Finding good people in {city} has become difficult now."),
            V("इसीलिए आपसे पूछ {g_raha} हूँ, आपके पास सूची रहती है।",
              "Isiliye aapse poochh {g_raha} hoon, aapke paas soochi rehti hai.",
              "That is why I am asking you; you keep a list."),
        ),
        OPT(
            V("पहले {days} दिन देख लेंगे, फिर पक्का कर देंगे।",
              "Pehle {days} din dekh lenge, phir pakka kar denge.",
              "We will see how it goes for {days} days and then make it permanent."),
            V("काम ठीक रहा तो {d2} से {salary} बढ़ा भी दूँगा।",
              "Kaam theek raha to {d2} se {salary} badha bhi doonga.",
              "If the work is good, I will raise {salary} from {d2} as well."),
        ),
        L(
            V("अगर {days} दिन में कोई नहीं मिला, तो त्योहार पर दिक़्क़त होगी।",
              "Agar {days} din mein koi nahin mila, to tyohaar par dikkat hogi.",
              "If nobody is found within {days} days, the festival will be difficult."),
            V("अगर {d1} से कोई आ जाए, तो मैं उसी दिन रख {g_lunga}।",
              "Agar {d1} se koi aa jaaye, to main usi din rakh {g_lunga}.",
              "If somebody can come from {d1}, I will take him on that day."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि कोई मिला या नहीं।",
              "Kripya {phone} par bata dijiye ki koi mila ya nahin.",
              "Please tell me on {phone} whether anybody has been found."),
            V("नाम मिलते ही {phone} पर भिजवा दीजिए।",
              "Naam milte hi {phone} par bhijva dijiye.",
              "As soon as you have a name, send it to {phone}."),
        ),
    ])


SCENARIOS = [sc_vendor, sc_stock, sc_shoprent, sc_staff]
