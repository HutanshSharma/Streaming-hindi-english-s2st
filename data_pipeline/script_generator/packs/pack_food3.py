# Food, third set: bakery orders, fish delivery, restaurant hygiene, cold drink crates.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, rupees, small


def b_bakery(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 16)
    return dict(
        name=name, city=S.pick(rng, E.CITY), shop=S.pick(rng, E.SHOP),
        sweet=S.pick(rng, E.SWEET), relation=S.pick(rng, E.RELATION_F),
        price=rupees(rng.choice([1200, 1800, 2400])),
        advance=rupees(rng.choice([500, 800, 1000])),
        ref=S.numeric_code(rng, 5, [5], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([6, 7]), rng.choice([0, 30]), "shaam"),
        kg=small(rng.choice([2, 3, 4])),
        days=small(rng.choice([2, 3, 4])), **g)


sc_bakery = Scenario(
    "bakery_order", "A birthday cake order written up wrong",
    ["amounts", "times", "numbers", "digits", "negation", "self-correction"],
    b_bakery,
    [
        L(
            V("{greet}, {name} {g_bol}, केक के ऑर्डर में ग़लती हो गई।",
              "{greet}, {name} {g_bol}, cake ke order mein galti ho gayi.",
              "{greet}, this is {name}; there is a mistake in the cake order."),
            V("{greet}, मैं {name} {g_bol} {city} से, पर्ची {ref} मेरी है।",
              "{greet}, main {name} {g_bol} {city} se, parchi {ref} meri hai.",
              "{greet}, this is {name} from {city}; slip {ref} is mine."),
            V("{d1} को {shop} पर {kg} किलो का ऑर्डर दिया था।",
              "{d1} ko {shop} par {kg} kilo ka order diya tha.",
              "On {d1} I placed an order at {shop} for {kg} kilos."),
            V("{name} {g_bol}, मेरी {relation} का जन्मदिन है।",
              "{name} {g_bol}, meri {relation} ka janmdin hai.",
              "This is {name}; it is my {relation} birthday."),
        ),
        L(
            V("पर्ची संख्या {ref} है और दाम {price} तय था।",
              "Parchi sankhya {ref} hai aur daam {price} tay tha.",
              "The slip number is {ref} and the price agreed was {price}."),
            V("{advance} अग्रिम भी दे दिया था।",
              "{advance} agrim bhi de diya tha.",
              "I had also paid {advance} as advance."),
        ),
        L(
            V("नाम की वर्तनी ग़लत लिख ली गई है।",
              "Naam ki vartani galat likh li gayi hai.",
              "The spelling of the name has been written wrong."),
            V("नहीं, सॉरी, नाम तो ठीक है, तारीख़ ग़लत लिखी है।",
              "Nahin, sorry, naam to theek hai, taareekh galat likhi hai.",
              "No, sorry, the name is fine; it is the date that is written wrong."),
        ),
        OPT(
            V("साथ में {sweet} भी मँगवाना था।",
              "Saath mein {sweet} bhi mangvaana tha.",
              "I also wanted {sweet} along with it."),
            V("वह पर्ची में कहीं नहीं दिख रहा।",
              "Wah parchi mein kahin nahin dikh raha.",
              "That does not show anywhere on the slip."),
        ),
        L(
            V("न मैंने ऑर्डर बदला, न रद्द किया।",
              "Na maine order badla, na radd kiya.",
              "I neither changed the order nor cancelled it."),
            V("{ref} पर जो लिखवाया था, वही चाहिए।",
              "{ref} par jo likhvaaya tha, wahi chaahiye.",
              "I want exactly what I had written down on {ref}."),
        ),
        OPT(
            V("मेवे से बच्चे को तकलीफ़ होती है।",
              "Meve se bachche ko takleef hoti hai.",
              "Nuts trouble the child."),
            V("यह पहले ही बता दिया था।",
              "Yah pehle hi bata diya tha.",
              "I had said this beforehand."),
        ),
        OPT(
            V("{d2} को {time} तक चाहिए।",
              "{d2} ko {time} tak chaahiye.",
              "It is needed by {time} on {d2}."),
            V("घर पर मेहमान आ जाएँगे।",
              "Ghar par mehmaan aa jaayenge.",
              "Guests will have arrived at home."),
        ),
        OPT(
            V("अगर {kg} किलो न बन सके, तो थोड़ा छोटा भी चल जाएगा।",
              "Agar {kg} kilo na ban sake, to thoda chhota bhi chal jaayega.",
              "If {kg} kilos cannot be made, a slightly smaller one will do."),
            V("पर नाम और तारीख़ सही होनी चाहिए।",
              "Par naam aur taareekh sahi honi chaahiye.",
              "But the name and the date must be right."),
        ),
        L(
            V("अगर {days} दिन में ठीक नहीं हुआ, तो मैं ऑर्डर रद्द कर {g_dunga}।",
              "Agar {days} din mein theek nahin hua, to main order radd kar {g_dunga}.",
              "If it is not corrected within {days} days, I will cancel the order."),
            V("अगर {price} में ही सुधार हो जाए, तो बाक़ी पैसा दे {g_dunga}।",
              "Agar {price} mein hi sudhaar ho jaaye, to baaki paisa de {g_dunga}.",
              "If the correction happens within {price}, I will pay the balance."),
        ),
        L(
            V("कृपया {phone} पर पुष्टि भेज दीजिए।",
              "Kripya {phone} par pushti bhej dijiye.",
              "Please send the confirmation to {phone}."),
            V("बनने से पहले {phone} पर तस्वीर भेज दीजिए।",
              "Banne se pehle {phone} par tasveer bhej dijiye.",
              "Send a picture to {phone} before making it."),
        ),
    ])


def b_fish(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 12)
    return dict(
        name=name, city=S.pick(rng, E.CITY), shop=S.pick(rng, E.SHOP),
        locality=S.pick(rng, E.LOCALITY),
        rate=rupees(rng.choice([280, 360, 450])),
        paid=rupees(rng.choice([840, 1080, 1350])),
        ref=S.numeric_code(rng, 6, [6], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([8, 9]), rng.choice([0, 30]), "subah"),
        kg=small(rng.choice([2, 3])),
        days=small(rng.choice([2, 3])), **g)


sc_fish = Scenario(
    "fish_delivery", "Fish delivered stale and short of weight",
    ["amounts", "times", "numbers", "digits", "negation", "condition"],
    b_fish,
    [
        L(
            V("{greet}, {name} {g_bol}, मछली बासी और तोल में कम निकली।",
              "{greet}, {name} {g_bol}, machhli baasi aur tol mein kam nikli.",
              "{greet}, this is {name}; the fish came stale and short of weight."),
            V("{greet}, मैं {name} {g_bol} {city} से, ऑर्डर {ref} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, order {ref} mera hai.",
              "{greet}, this is {name} from {city}; order {ref} is mine."),
            V("{d1} को {time} पर {kg} किलो मँगवाई थी।",
              "{d1} ko {time} par {kg} kilo mangvaayi thi.",
              "At {time} on {d1} I had ordered {kg} kilos."),
            V("{name} {g_bol}, {paid} दे {g_chuka} हूँ, सामान ठीक नहीं था।",
              "{name} {g_bol}, {paid} de {g_chuka} hoon, saamaan theek nahin tha.",
              "This is {name}; I have paid {paid} and the goods were not right."),
        ),
        L(
            V("ऑर्डर संख्या {ref} है और भाव {rate} प्रति किलो था।",
              "Order sankhya {ref} hai aur bhaav {rate} prati kilo tha.",
              "The order number is {ref} and the rate was {rate} a kilo."),
            V("घर {locality} में है, वहीं पहुँचाई गई।",
              "Ghar {locality} mein hai, wahin pahunchaai gayi.",
              "The house is in {locality} and it was delivered there."),
        ),
        L(
            V("तोलकर देखा, आधा किलो कम था।",
              "Tolkar dekha, aadha kilo kam tha.",
              "I weighed it and it was half a kilo short."),
            V("बर्फ़ का वज़न भी उसी में जोड़ दिया गया।",
              "Barf ka wazan bhi usi mein jod diya gaya.",
              "The weight of the ice was counted into it as well."),
        ),
        OPT(
            V("गंध से ही पता चल गया कि ताज़ी नहीं है।",
              "Gandh se hi pata chal gaya ki taazi nahin hai.",
              "The smell alone made it clear it was not fresh."),
            V("हमने पकाई ही नहीं।",
              "Hamne pakaai hi nahin.",
              "We did not even cook it."),
        ),
        L(
            V("न मैंने देर से दरवाज़ा खोला, न सामान बाहर रखा।",
              "Na maine der se darwaaza khola, na saamaan baahar rakha.",
              "I neither opened the door late nor left the goods outside."),
            V("{ref} पर समय {time} दर्ज है।",
              "{ref} par samay {time} darj hai.",
              "The time {time} is recorded on {ref}."),
        ),
        OPT(
            V("पहले दो बार सामान अच्छा आया था।",
              "Pehle do baar saamaan achchha aaya tha.",
              "The first two times the goods came good."),
            V("इसीलिए दोबारा मँगवाया था।",
              "Isiliye dobaara mangvaaya tha.",
              "That is why I ordered again."),
        ),
        OPT(
            V("अगर पैसा नहीं लौटा सकते, तो अगली बार ताज़ा भेज दीजिए।",
              "Agar paisa nahin lautaa sakte, to agli baar taaza bhej dijiye.",
              "If you cannot refund, send fresh goods next time."),
            V("हिसाब उसमें जोड़ लीजिए।",
              "Hisaab usmein jod lijiye.",
              "Adjust the amount in that."),
        ),
        OPT(
            V("घर में मेहमान आए थे, खाना बाहर से मँगाना पड़ा।",
              "Ghar mein mehmaan aaye the, khaana baahar se mangaana pada.",
              "Guests had come home and we had to order food from outside."),
            V("वह ख़र्च अलग हुआ।",
              "Wah kharch alag hua.",
              "That was an extra expense."),
        ),
        L(
            V("अगर {days} दिन में जवाब नहीं आया, तो मैं और कहीं से लेने लग {g_jaunga}।",
              "Agar {days} din mein jawaab nahin aaya, to main aur kahin se lene lag {g_jaunga}.",
              "If no reply comes within {days} days, I will start buying elsewhere."),
            V("अगर {ref} पर पैसा लौट जाए, तो मामला ख़त्म।",
              "Agar {ref} par paisa laut jaaye, to maamla khatm.",
              "If the money is refunded against {ref}, the matter ends."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि क्या कर सकते हैं।",
              "Kripya {phone} par bata dijiye ki kya kar sakte hain.",
              "Please tell me on {phone} what you can do."),
            V("{d2} तक {phone} पर जवाब दे दीजिए।",
              "{d2} tak {phone} par jawaab de dijiye.",
              "Reply on {phone} by {d2}."),
        ),
    ])


def b_hygiene(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 14)
    return dict(
        name=name, city=S.pick(rng, E.CITY), dept=S.pick(rng, E.DEPARTMENT),
        shop=S.pick(rng, E.SHOP), dish=S.pick(rng, E.DISH),
        bill=rupees(rng.choice([480, 760, 1100])),
        ref=S.numeric_code(rng, 7, [3, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([8, 9]), rng.choice([0, 30]), "raat"),
        people=small(rng.choice([3, 4, 5])),
        days=small(rng.choice([2, 3, 5])), **g)


sc_hygiene = Scenario(
    "restaurant_hygiene", "Reporting unhygienic food served at an eatery",
    ["organisations", "amounts", "times", "numbers", "digits", "negation"],
    b_hygiene,
    [
        L(
            V("{greet}, {name} {g_bol}, एक होटल के खाने की शिकायत करनी है।",
              "{greet}, {name} {g_bol}, ek hotel ke khaane ki shikaayat karni hai.",
              "{greet}, this is {name}; I want to complain about the food at an eatery."),
            V("{greet}, मैं {name} {g_bol} {city} से, पर्ची {ref} मेरे पास है।",
              "{greet}, main {name} {g_bol} {city} se, parchi {ref} mere paas hai.",
              "{greet}, this is {name} from {city}; I have slip {ref}."),
            V("{d1} को {time} पर {shop} में खाना खाया था।",
              "{d1} ko {time} par {shop} mein khaana khaaya tha.",
              "At {time} on {d1} we ate at {shop}."),
            V("{name} {g_bol}, {people} लोग थे, सबकी तबीयत ख़राब हो गई।",
              "{name} {g_bol}, {people} log the, sabki tabeeyat kharaab ho gayi.",
              "This is {name}; we were {people} people and all of us fell ill."),
        ),
        L(
            V("पर्ची संख्या {ref} है और बिल {bill} का था।",
              "Parchi sankhya {ref} hai aur bill {bill} ka tha.",
              "The slip number is {ref} and the bill was {bill}."),
            V("{dish} में से बास आ रही थी।",
              "{dish} mein se baas aa rahi thi.",
              "The {dish} smelt off."),
        ),
        L(
            V("रसोई की तरफ़ पानी भरा था, मक्खियाँ भी बहुत थीं।",
              "Rasoi ki taraf paani bhara tha, makkhiyaan bhi bahut theen.",
              "There was standing water near the kitchen and plenty of flies too."),
            V("बर्तन भी ठीक से धुले नहीं थे।",
              "Bartan bhi theek se dhule nahin the.",
              "The utensils were not properly washed either."),
        ),
        OPT(
            V("रात में दो लोगों को उल्टी हुई।",
              "Raat mein do logon ko ulti hui.",
              "Two people vomited during the night."),
            V("दवा भी लेनी पड़ी।",
              "Dawa bhi leni padi.",
              "Medicine had to be taken as well."),
        ),
        L(
            V("न हमने बाहर कुछ और खाया, न पानी बाहर का पिया।",
              "Na hamne baahar kuch aur khaaya, na paani baahar ka piya.",
              "We ate nothing else outside and drank no outside water."),
            V("{ref} पर पूरा ब्योरा लिखा है।",
              "{ref} par poora byora likha hai.",
              "The full details are written on {ref}."),
        ),
        OPT(
            V("वहाँ और भी लोग बैठे थे।",
              "Wahaan aur bhi log baithe the.",
              "Other people were sitting there as well."),
            V("उनका भी हाल पूछना चाहिए।",
              "Unka bhi haal poochhna chaahiye.",
              "Their condition should be asked about too."),
        ),
        OPT(
            V("मुझे पैसा वापस नहीं चाहिए।",
              "Mujhe paisa waapas nahin chaahiye.",
              "I do not want the money back."),
            V("बस जाँच हो जानी चाहिए।",
              "Bas jaanch ho jaani chaahiye.",
              "Only an inspection should happen."),
        ),
        OPT(
            V("अगर मुझे गवाही देनी हो, तो दे {g_dunga}।",
              "Agar mujhe gawaahi deni ho, to de {g_dunga}.",
              "If I have to give evidence, I will give it."),
            V("पर्ची भी जमा करा {g_dunga}।",
              "Parchi bhi jama kara {g_dunga}.",
              "I will hand in the slip too."),
        ),
        L(
            V("अगर {days} दिन में जाँच नहीं हुई, तो मैं लिखकर दे {g_dunga}।",
              "Agar {days} din mein jaanch nahin hui, to main likhkar de {g_dunga}.",
              "If no inspection happens within {days} days, I will put it in writing."),
            V("अगर {ref} पर कार्रवाई हो जाए, तो आगे किसी का नुक़सान नहीं होगा।",
              "Agar {ref} par kaarvaai ho jaaye, to aage kisi ka nuqsaan nahin hoga.",
              "If action is taken on {ref}, nobody else will come to harm."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि शिकायत दर्ज हुई या नहीं।",
              "Kripya {phone} par bata dijiye ki shikaayat darj hui ya nahin.",
              "Please tell me on {phone} whether the complaint was registered."),
            V("{d2} तक {phone} पर ख़बर कर दीजिए।",
              "{d2} tak {phone} par khabar kar dijiye.",
              "Let me know on {phone} by {d2}."),
        ),
    ])


SCENARIOS = [sc_bakery, sc_fish, sc_hygiene]
