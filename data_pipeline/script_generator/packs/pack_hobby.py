# Hobbies and small pleasures: cycle repair, plant nursery, aquarium, art class.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, rupees, small


def b_cycle(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 14)
    return dict(
        name=name, city=S.pick(rng, E.CITY), shop=S.pick(rng, E.SHOP),
        locality=S.pick(rng, E.LOCALITY),
        quote=rupees(rng.choice([450, 700, 950])),
        billed=rupees(rng.choice([1200, 1600, 2100])),
        ref=S.numeric_code(rng, 5, [5], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([6, 7]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([2, 3, 4])), **g)


sc_cycle = Scenario(
    "cycle_repair", "A bicycle service billed well above the quote",
    ["amounts", "times", "organisations", "digits", "negation", "self-correction"],
    b_cycle,
    [
        L(
            V("{greet}, {name} {g_bol}, साइकिल की मरम्मत का बिल बहुत बढ़ गया।",
              "{greet}, {name} {g_bol}, cycle ki marammat ka bill bahut badh gaya.",
              "{greet}, this is {name}; the bicycle repair bill has gone up a lot."),
            V("{greet}, मैं {name} {g_bol} {city} से, पर्ची {ref} मेरी है।",
              "{greet}, main {name} {g_bol} {city} se, parchi {ref} meri hai.",
              "{greet}, this is {name} from {city}; slip {ref} is mine."),
            V("{d1} को {shop} पर साइकिल दी थी।",
              "{d1} ko {shop} par cycle di thi.",
              "On {d1} I left the bicycle at {shop}."),
            V("{name} {g_bol}, {quote} कहा था, {billed} माँगा जा रहा है।",
              "{name} {g_bol}, {quote} kaha tha, {billed} maanga ja raha hai.",
              "This is {name}; {quote} was quoted and {billed} is being asked."),
        ),
        L(
            V("पर्ची संख्या {ref} है और {shop} की है।",
              "Parchi sankhya {ref} hai aur {shop} ki hai.",
              "The slip number is {ref} and it is from {shop}."),
            V("घर {locality} में है, वहीं से लाया था।",
              "Ghar {locality} mein hai, wahin se laaya tha.",
              "The house is in {locality} and I brought it from there."),
        ),
        L(
            V("ब्रेक और चेन, इतना ही काम कहा था।",
              "Brake aur chain, itna hi kaam kaha tha.",
              "Brakes and chain, that is all the work I asked for."),
            V("नहीं, सॉरी, हवा भी भरवानी थी, पर टायर नहीं बदलवाना था।",
              "Nahin, sorry, hawa bhi bharvaani thi, par tyre nahin badalvaana tha.",
              "No, sorry, I also wanted air, but not a tyre change."),
        ),
        OPT(
            V("सीट भी बदल दी गई, जो मैंने नहीं कहा था।",
              "Seat bhi badal di gayi, jo maine nahin kaha tha.",
              "The seat was also changed, which I had not asked for."),
            V("पुरानी सीट ठीक ही थी।",
              "Puraani seat theek hi thi.",
              "The old seat was perfectly fine."),
        ),
        L(
            V("न मैंने कुछ और काम कहा, न काग़ज़ पर दस्तख़त किए।",
              "Na maine kuch aur kaam kaha, na kaagaz par dastakhat kiye.",
              "I asked for no other work and signed no paper."),
            V("{ref} पर मेरा कहा हुआ लिखा होगा।",
              "{ref} par mera kaha hua likha hoga.",
              "What I asked for will be written on {ref}."),
        ),
        OPT(
            V("रोज़ सुबह {time} पर साइकिल से {g_jata} हूँ।",
              "Roz subah {time} par cycle se {g_jata} hoon.",
              "I ride the bicycle at {time} every morning."),
            V("दो दिन से पैदल जा {g_raha} हूँ।",
              "Do din se paidal ja {g_raha} hoon.",
              "For two days I have been walking."),
        ),
        OPT(
            V("अगर पुरानी सीट लगा दीजिए, तो वह पैसा मत लीजिए।",
              "Agar puraani seat laga dijiye, to wah paisa mat lijiye.",
              "If you refit the old seat, do not charge for that."),
            V("बाक़ी काम का पैसा दे {g_dunga}।",
              "Baaki kaam ka paisa de {g_dunga}.",
              "I will pay for the rest of the work."),
        ),
        OPT(
            V("साइकिल बच्चे के स्कूल जाने के काम आती है।",
              "Cycle bachche ke school jaane ke kaam aati hai.",
              "The bicycle is used for the child to go to school."),
            V("इसीलिए जल्दी चाहिए।",
              "Isiliye jaldi chaahiye.",
              "That is why I need it soon."),
        ),
        L(
            V("अगर {days} दिन में हिसाब ठीक नहीं हुआ, तो मैं साइकिल वैसे ही ले आ {g_jaunga}।",
              "Agar {days} din mein hisaab theek nahin hua, to main cycle waise hi le aa {g_jaunga}.",
              "If the bill is not set right within {days} days, I will take the bicycle as it is."),
            V("अगर {quote} पर बात बन जाए, तो मैं आज ही आ {g_jaunga}।",
              "Agar {quote} par baat ban jaaye, to main aaj hi aa {g_jaunga}.",
              "If it settles at {quote}, I will come today itself."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki kya tay hua.",
              "Please tell me on {phone} what has been decided."),
            V("{d2} तक {phone} पर जवाब दे दीजिए।",
              "{d2} tak {phone} par jawaab de dijiye.",
              "Reply on {phone} by {d2}."),
        ),
    ])


def b_nursery(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, city=S.pick(rng, E.CITY), shop=S.pick(rng, E.SHOP),
        locality=S.pick(rng, E.LOCALITY),
        price=rupees(rng.choice([1400, 2200, 3000])),
        ref=S.numeric_code(rng, 6, [6], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        plants=small(rng.choice([8, 12, 16])),
        weeks=small(rng.choice([2, 3, 4])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_nursery = Scenario(
    "plant_nursery", "Nursery plants that dried up within weeks",
    ["amounts", "numbers", "organisations", "digits", "negation", "condition"],
    b_nursery,
    [
        L(
            V("{greet}, {name} {g_bol}, नर्सरी से लाए पौधे सूख गए।",
              "{greet}, {name} {g_bol}, nursery se laaye paudhe sookh gaye.",
              "{greet}, this is {name}; the plants I brought from the nursery have dried up."),
            V("{greet}, मैं {name} {g_bol} {city} से, पर्ची {ref} मेरी है।",
              "{greet}, main {name} {g_bol} {city} se, parchi {ref} meri hai.",
              "{greet}, this is {name} from {city}; slip {ref} is mine."),
            V("{d1} को {shop} से {plants} पौधे लिए थे।",
              "{d1} ko {shop} se {plants} paudhe liye the.",
              "On {d1} I bought {plants} plants from {shop}."),
            V("{name} {g_bol}, {weeks} हफ़्ते में आधे से ज़्यादा मर गए।",
              "{name} {g_bol}, {weeks} hafte mein aadhe se zyaada mar gaye.",
              "This is {name}; in {weeks} weeks more than half have died."),
        ),
        L(
            V("पर्ची संख्या {ref} है और दाम {price} था।",
              "Parchi sankhya {ref} hai aur daam {price} tha.",
              "The slip number is {ref} and the price was {price}."),
            V("घर {locality} में है, छत पर रखे थे।",
              "Ghar {locality} mein hai, chhat par rakhe the.",
              "The house is in {locality} and they were kept on the terrace."),
        ),
        L(
            V("आपने जैसा कहा था, वैसा ही पानी दिया।",
              "Aapne jaisa kaha tha, waisa hi paani diya.",
              "I watered them exactly as you had said."),
            V("खाद भी आपकी ही दी हुई डाली।",
              "Khaad bhi aapki hi di hui daali.",
              "I even used the manure you gave."),
        ),
        OPT(
            V("जड़ देखी, तो मिट्टी बहुत सख़्त निकली।",
              "Jad dekhi, to mitti bahut sakht nikli.",
              "When I looked at the roots, the soil turned out very hard."),
            V("गमले में पानी ठहरता ही नहीं था।",
              "Gamle mein paani thehrta hi nahin tha.",
              "The water simply did not hold in the pot."),
        ),
        L(
            V("न मैंने उन्हें धूप में छोड़ा, न खाद ज़्यादा डाली।",
              "Na maine unhen dhoop mein chhoda, na khaad zyaada daali.",
              "I neither left them in the harsh sun nor overfed them."),
            V("{plants} में से चार ही बचे हैं।",
              "{plants} mein se chaar hi bache hain.",
              "Out of {plants}, only four are left."),
        ),
        OPT(
            V("पड़ोस में भी वहीं से पौधे लिए गए थे।",
              "Pados mein bhi wahin se paudhe liye gaye the.",
              "Plants had been bought from there next door too."),
            V("उनका भी यही हाल हुआ।",
              "Unka bhi yahi haal hua.",
              "They fared the same way."),
        ),
        OPT(
            V("अगर पैसा न लौटा सकें, तो नए पौधे दे दीजिए।",
              "Agar paisa na lautaa saken, to naye paudhe de dijiye.",
              "If you cannot refund, give new plants."),
            V("इस बार मिट्टी भी बदल दीजिए।",
              "Is baar mitti bhi badal dijiye.",
              "This time change the soil as well."),
        ),
        OPT(
            V("बाग़वानी का शौक़ है, इसीलिए इतने लिए थे।",
              "Baagvaani ka shauq hai, isiliye itne liye the.",
              "Gardening is a hobby of mine, which is why I bought so many."),
            V("आगे भी आपसे ही लेना {g_chahta}।",
              "Aage bhi aapse hi lena {g_chahta}.",
              "I want to keep buying from you in future too."),
        ),
        L(
            V("अगर {days} दिन में जवाब नहीं आया, तो मैं कहीं और से लूँगा।",
              "Agar {days} din mein jawaab nahin aaya, to main kahin aur se loonga.",
              "If no reply comes within {days} days, I will buy elsewhere."),
            V("अगर {ref} पर नए पौधे मिल जाएँ, तो मामला ख़त्म।",
              "Agar {ref} par naye paudhe mil jaayen, to maamla khatm.",
              "If new plants are given against {ref}, the matter ends."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि कब आ {g_sakta}।",
              "Kripya {phone} par bata dijiye ki kab aa {g_sakta}.",
              "Please tell me on {phone} when I can come."),
            V("{d2} तक {phone} पर ख़बर कर दीजिए।",
              "{d2} tak {phone} par khabar kar dijiye.",
              "Let me know on {phone} by {d2}."),
        ),
    ])


def b_aquarium(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 16)
    return dict(
        name=name, city=S.pick(rng, E.CITY), shop=S.pick(rng, E.SHOP),
        relation=S.pick(rng, E.RELATION_M),
        price=rupees(rng.choice([2800, 4200, 6000])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        fish=small(rng.choice([8, 12, 15])),
        days=small(rng.choice([2, 3, 5])), **g)


sc_aquarium = Scenario(
    "aquarium_setup", "A new fish tank leaking and the pump not working",
    ["amounts", "numbers", "organisations", "digits", "negation", "condition"],
    b_aquarium,
    [
        L(
            V("{greet}, {name} {g_bol}, नया मछली का टैंक रिस रहा है।",
              "{greet}, {name} {g_bol}, naya machhli ka tank ris raha hai.",
              "{greet}, this is {name}; the new fish tank is leaking."),
            V("{greet}, मैं {name} {g_bol} {city} से, बिल {ref} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, bill {ref} mera hai.",
              "{greet}, this is {name} from {city}; bill {ref} is mine."),
            V("{d1} को {shop} से {price} में पूरा सेट लिया था।",
              "{d1} ko {shop} se {price} mein poora set liya tha.",
              "On {d1} I bought the whole set from {shop} for {price}."),
            V("{name} {g_bol}, पंप भी नहीं चल रहा।",
              "{name} {g_bol}, pump bhi nahin chal raha.",
              "This is {name}; the pump is not working either."),
        ),
        L(
            V("बिल संख्या {ref} है और {shop} से लिया था।",
              "Bill sankhya {ref} hai aur {shop} se liya tha.",
              "The bill number is {ref} and it was bought from {shop}."),
            V("साथ में {fish} मछलियाँ भी ली थीं।",
              "Saath mein {fish} machhliyaan bhi li theen.",
              "I had also bought {fish} fish with it."),
        ),
        L(
            V("कोने से पानी टपकता है, नीचे गीला हो जाता है।",
              "Kone se paani tapakta hai, neeche geela ho jaata hai.",
              "Water drips from a corner and the floor gets wet."),
            V("पंप चलाने पर आवाज़ आती है, हवा नहीं निकलती।",
              "Pump chalaane par aawaaz aati hai, hawa nahin nikalti.",
              "The pump makes a noise but no air comes out."),
        ),
        OPT(
            V("मेरे {relation} ने मुझे यह दिलवाया था।",
              "Mere {relation} ne mujhe yah dilvaaya tha.",
              "My {relation} had this bought for me."),
            V("बच्चे रोज़ देखते हैं।",
              "Bachche roz dekhte hain.",
              "The children look at it every day."),
        ),
        L(
            V("न टैंक गिरा, न किसी ने ठोका।",
              "Na tank gira, na kisi ne thoka.",
              "The tank was not dropped, and nobody knocked it."),
            V("{ref} पर एक हफ़्ते की गारंटी लिखी है।",
              "{ref} par ek hafte ki guarantee likhi hai.",
              "A one-week guarantee is written on {ref}."),
        ),
        OPT(
            V("दो मछलियाँ मर भी गईं।",
              "Do machhliyaan mar bhi gayeen.",
              "Two of the fish have died as well."),
            V("पानी साफ़ नहीं रह पाता।",
              "Paani saaf nahin reh paata.",
              "The water cannot stay clean."),
        ),
        OPT(
            V("अगर टैंक बदलना पड़े, तो बदल दीजिए।",
              "Agar tank badalna pade, to badal dijiye.",
              "If the tank has to be replaced, replace it."),
            V("पंप भी नया लगा दीजिए।",
              "Pump bhi naya laga dijiye.",
              "Put in a new pump too."),
        ),
        OPT(
            V("घर पर आकर देख लीजिए, मैं शाम को मिल {g_jaunga}।",
              "Ghar par aakar dekh lijiye, main shaam ko mil {g_jaunga}.",
              "Come and see at home; you will find me in the evening."),
            V("टैंक उठाकर लाना मुश्किल है।",
              "Tank uthaakar laana mushkil hai.",
              "Carrying the tank over is difficult."),
        ),
        L(
            V("अगर {days} दिन में कुछ नहीं हुआ, तो मैं पैसा वापस माँग {g_lunga}।",
              "Agar {days} din mein kuch nahin hua, to main paisa waapas maang {g_lunga}.",
              "If nothing is done within {days} days, I will ask for my money back."),
            V("अगर {ref} पर बदली हो जाए, तो मुझे कोई शिकायत नहीं।",
              "Agar {ref} par badli ho jaaye, to mujhe koi shikaayat nahin.",
              "If a replacement is given against {ref}, I have no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि आदमी कब आएगा।",
              "Kripya {phone} par bata dijiye ki aadmi kab aayega.",
              "Please tell me on {phone} when the man will come."),
            V("{d2} तक {phone} पर जवाब दे दीजिए।",
              "{d2} tak {phone} par jawaab de dijiye.",
              "Reply on {phone} by {d2}."),
        ),
    ])


def b_artclass(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 20)
    return dict(
        name=name, city=S.pick(rng, E.CITY), school=S.pick(rng, E.SCHOOL),
        relation=S.pick(rng, E.RELATION_F),
        fee=rupees(rng.choice([1500, 2200, 3000])),
        ref=S.numeric_code(rng, 6, [6], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([4, 5]), rng.choice([0, 30]), "shaam"),
        classes=small(rng.choice([8, 10, 12])),
        held=small(rng.choice([3, 4, 5])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_artclass = Scenario(
    "art_class", "A paid art course with half the classes never held",
    ["amounts", "times", "numbers", "organisations", "digits", "condition"],
    b_artclass,
    [
        L(
            V("{greet}, {name} {g_bol}, चित्रकला की कक्षाएँ पूरी नहीं हुईं।",
              "{greet}, {name} {g_bol}, chitrakala ki kakshaayen poori nahin hueen.",
              "{greet}, this is {name}; the drawing classes were not completed."),
            V("{greet}, मैं {name} {g_bol} {city} से, रसीद {ref} मेरी है।",
              "{greet}, main {name} {g_bol} {city} se, raseed {ref} meri hai.",
              "{greet}, this is {name} from {city}; receipt {ref} is mine."),
            V("{d1} को {fee} देकर {classes} कक्षाओं के लिए नाम लिखवाया था।",
              "{d1} ko {fee} dekar {classes} kakshaaon ke liye naam likhvaaya tha.",
              "On {d1} I paid {fee} and enrolled for {classes} classes."),
            V("{name} {g_bol}, अब तक सिर्फ़ {held} कक्षाएँ हुई हैं।",
              "{name} {g_bol}, ab tak sirf {held} kakshaayen hui hain.",
              "This is {name}; only {held} classes have been held so far."),
        ),
        L(
            V("रसीद संख्या {ref} है और {school} के परिसर में कक्षा लगती है।",
              "Raseed sankhya {ref} hai aur {school} ke parisar mein kaksha lagti hai.",
              "The receipt number is {ref} and the class is held on the {school} premises."),
            V("मेरी {relation} उसमें जाती है।",
              "Meri {relation} usmein jaati hai.",
              "My {relation} attends it."),
        ),
        L(
            V("शाम {time} का समय तय था।",
              "Shaam {time} ka samay tay tha.",
              "The time fixed was {time} in the evening."),
            V("कई बार जाकर पता चला कि शिक्षक नहीं आए।",
              "Kai baar jaakar pata chala ki shikshak nahin aaye.",
              "Several times on reaching we learnt the teacher had not come."),
        ),
        OPT(
            V("सामान भी हमें ही ख़रीदना पड़ा।",
              "Saamaan bhi hamen hi khareedna pada.",
              "We had to buy the materials ourselves as well."),
            V("बताया गया था कि फ़ीस में शामिल है।",
              "Bataaya gaya tha ki fees mein shaamil hai.",
              "I had been told it was included in the fee."),
        ),
        L(
            V("न हमने कोई कक्षा छोड़ी, न देर से पहुँचे।",
              "Na hamne koi kaksha chhodi, na der se pahunche.",
              "We missed no class and never arrived late."),
            V("{ref} पर {classes} ही लिखा है।",
              "{ref} par {classes} hi likha hai.",
              "{classes} is what is written on {ref}."),
        ),
        OPT(
            V("बच्ची का मन बहुत लगता है।",
              "Bachchi ka man bahut lagta hai.",
              "The child enjoys it very much."),
            V("इसीलिए मैं बात कर {g_raha} हूँ।",
              "Isiliye main baat kar {g_raha} hoon.",
              "That is exactly why I am raising it."),
        ),
        OPT(
            V("अगर बाक़ी कक्षाएँ करवा दीजिए, तो पैसा वापस नहीं चाहिए।",
              "Agar baaki kakshaayen karvaa dijiye, to paisa waapas nahin chaahiye.",
              "If the remaining classes are held, I do not want a refund."),
            V("दिन बदल जाए, तो भी चल जाएगा।",
              "Din badal jaaye, to bhi chal jaayega.",
              "Even if the day changes, that is fine."),
        ),
        OPT(
            V("शिक्षक का नंबर दे दीजिए।",
              "Shikshak ka number de dijiye.",
              "Please give me the teacher number."),
            V("मैं ख़ुद समय पूछ {g_lunga}।",
              "Main khud samay poochh {g_lunga}.",
              "I will ask about the timing myself."),
        ),
        L(
            V("अगर {days} दिन में कक्षाएँ शुरू नहीं हुईं, तो मैं फ़ीस वापस माँग {g_lunga}।",
              "Agar {days} din mein kakshaayen shuru nahin hueen, to main fees waapas maang {g_lunga}.",
              "If the classes do not resume within {days} days, I will ask for the fee back."),
            V("अगर {d2} से नियमित हो जाएँ, तो मुझे कोई शिकायत नहीं।",
              "Agar {d2} se niyamit ho jaayen, to mujhe koi shikaayat nahin.",
              "If they become regular from {d2}, I have no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि आगे का समय क्या रहेगा।",
              "Kripya {phone} par bata dijiye ki aage ka samay kya rahega.",
              "Please tell me on {phone} what the timing will be from now."),
            V("तय हो जाए तो {phone} पर भेज दीजिए।",
              "Tay ho jaaye to {phone} par bhej dijiye.",
              "Once fixed, send it to {phone}."),
        ),
    ])


SCENARIOS = [sc_cycle, sc_nursery, sc_aquarium, sc_artclass]
