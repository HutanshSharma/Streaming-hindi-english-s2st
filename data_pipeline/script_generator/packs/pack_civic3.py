# Municipal counters, third set: stray dogs, tree cutting, encroachment, parks.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_strays(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 15)
    return dict(
        name=name, locality=S.pick(rng, E.LOCALITY), city=S.pick(rng, E.CITY),
        hospital=S.pick(rng, E.HOSPITAL), child=S.person(rng),
        ward=small(rng.randrange(2, 55)),
        dogs=small(rng.choice([6, 9, 14, 20])),
        cost=rupees(rng.choice([1200, 2200, 3500])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 9)),
        days=small(rng.choice([3, 5, 7])), **g)


sc_strays = Scenario(
    "stray_dogs", "A pack of stray dogs in a lane after a child was bitten",
    ["places", "numbers", "amounts", "digits", "negation", "condition"],
    b_strays,
    [
        L(
            V("{greet}, {name} {g_bol} {locality} से, आवारा कुत्तों की शिकायत है।",
              "{greet}, {name} {g_bol} {locality} se, aavaara kutton ki shikaayat hai.",
              "{greet}, this is {name} from {locality}; I have a complaint about stray dogs."),
            V("{greet}, मैं {name} {g_bol}, वार्ड {ward} में {g_rehta} हूँ।",
              "{greet}, main {name} {g_bol}, ward {ward} mein {g_rehta} hoon.",
              "{greet}, this is {name}; I live in ward {ward}."),
            V("{d1} को {child} को काट लिया था, टीके लगवाने पड़े।",
              "{d1} ko {child} ko kaat liya tha, teeke lagvaane pade.",
              "On {d1} {child} was bitten, and injections had to be given."),
            V("{name} {g_bol}, गली में क़रीब {dogs} कुत्ते रहते हैं।",
              "{name} {g_bol}, gali mein kareeb {dogs} kutte rehte hain.",
              "This is {name}; about {dogs} dogs live in the lane."),
        ),
        L(
            V("शिकायत संख्या {ref} है और गली वार्ड {ward} में है।",
              "Shikaayat sankhya {ref} hai aur gali ward {ward} mein hai.",
              "The complaint number is {ref} and the lane is in ward {ward}."),
            V("{weeks} हफ़्ते से कोई देखने नहीं आया।",
              "{weeks} hafte se koi dekhne nahin aaya.",
              "For {weeks} weeks nobody has come to look."),
        ),
        L(
            V("{hospital} में टीकों पर {cost} ख़र्च हुआ था।",
              "{hospital} mein teekon par {cost} kharch hua tha.",
              "{cost} was spent on the injections at {hospital}."),
            V("अब बच्चे गली में खेलने से डरते हैं।",
              "Ab bachche gali mein khelne se darte hain.",
              "Now the children are afraid to play in the lane."),
        ),
        OPT(
            V("सुबह-शाम निकलना भी मुश्किल हो गया है।",
              "Subah-shaam nikalna bhi mushkil ho gaya hai.",
              "Even going out morning and evening has become difficult."),
            V("बुज़ुर्ग लोग अकेले बाहर नहीं जा पाते।",
              "Buzurg log akele baahar nahin ja paate.",
              "Elderly people cannot go out alone."),
        ),
        L(
            V("गली में किसी ने उन्हें परेशान नहीं किया, यह हम सब जानते हैं।",
              "Gali mein kisi ne unhen pareshaan nahin kiya, yah hum sab jaante hain.",
              "Nobody in the lane has troubled them; we all know that."),
            V("न कोई मारता है, न कोई भगाता है।",
              "Na koi maarta hai, na koi bhagaata hai.",
              "Nobody beats them and nobody drives them off."),
        ),
        OPT(
            V("{city} में नसबंदी का इंतज़ाम है, ऐसा सुना है।",
              "{city} mein nasbandi ka intazaam hai, aisa suna hai.",
              "I hear there is a sterilisation programme in {city}."),
            V("एक बार गाड़ी भिजवा दीजिए, {dogs} कुत्ते हैं।",
              "Ek baar gaadi bhijva dijiye, {dogs} kutte hain.",
              "Send a van once; there are {dogs} dogs."),
        ),
        OPT(
            V("{d2} को भी एक बच्चे को दौड़ा लिया था।",
              "{d2} ko bhi ek bachche ko dauda liya tha.",
              "On {d2} they chased another child as well."),
            V("उस दिन से सब और डर गए हैं।",
              "Us din se sab aur dar gaye hain.",
              "Since that day everyone is more frightened."),
        ),
        OPT(
            V("हम उन्हें नुक़सान नहीं पहुँचाना चाहते।",
              "Hum unhen nuksaan nahin pahunchaana chaahte.",
              "We do not want them harmed."),
            V("बस नसबंदी और टीके लग जाएँ, इतना काफ़ी है।",
              "Bas nasbandi aur teeke lag jaayen, itna kaafi hai.",
              "Sterilisation and vaccination would be enough."),
        ),
        L(
            V("अगर {days} दिन में कुछ नहीं हुआ, तो हम सब दफ़्तर आएँगे।",
              "Agar {days} din mein kuch nahin hua, to hum sab daftar aayenge.",
              "If nothing happens within {days} days, we will all come to the office."),
            V("अगर गाड़ी आ जाए, तो गली के लोग मदद कर देंगे।",
              "Agar gaadi aa jaaye, to gali ke log madad kar denge.",
              "If a van comes, the people of the lane will help."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर कब आएँगे।",
              "Kripya {phone} par bata dijiye ki {ref} par kab aayenge.",
              "Please tell me on {phone} when you will come for {ref}."),
            V("गाड़ी भेजने से पहले {phone} पर ख़बर कर दीजिए।",
              "Gaadi bhejne se pehle {phone} par khabar kar dijiye.",
              "Before sending a van, let me know on {phone}."),
        ),
    ])


def b_tree(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, locality=S.pick(rng, E.LOCALITY), city=S.pick(rng, E.CITY),
        apartment=S.pick(rng, E.APARTMENT),
        fee=rupees(rng.choice([1500, 2500, 4000])),
        ward=small(rng.randrange(2, 55)),
        app=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(2, 10)),
        days=small(rng.choice([5, 7, 10])), **g)


sc_tree = Scenario(
    "tree_branch", "A leaning branch over a lane that nobody will cut",
    ["places", "amounts", "numbers", "digits", "negation", "condition"],
    b_tree,
    [
        L(
            V("{greet}, {name} {g_bol} {locality} से, एक पेड़ की शाख की शिकायत है।",
              "{greet}, {name} {g_bol} {locality} se, ek ped ki shaakh ki shikaayat hai.",
              "{greet}, this is {name} from {locality}; I have a complaint about a tree branch."),
            V("{greet}, मैं {name} {g_bol} {apartment} में {g_rehta} हूँ।",
              "{greet}, main {name} {g_bol} {apartment} mein {g_rehta} hoon.",
              "{greet}, this is {name}; I live in {apartment}."),
            V("शाख बिजली के तारों पर झुक गई है, वार्ड {ward} में है।",
              "Shaakh bijli ke taaron par jhuk gayi hai, ward {ward} mein hai.",
              "The branch has leaned onto the electric wires; it is in ward {ward}."),
            V("{name} {g_bol}, {d1} को आवेदन {app} दे {g_chuka} हूँ।",
              "{name} {g_bol}, {d1} ko aavedan {app} de {g_chuka} hoon.",
              "This is {name}; I gave application {app} on {d1}."),
        ),
        L(
            V("आवेदन संख्या {app} है और {fee} भी जमा कर {g_chuka} हूँ।",
              "Aavedan sankhya {app} hai aur {fee} bhi jama kar {g_chuka} hoon.",
              "The application number is {app} and I have paid {fee} as well."),
            V("{months} महीने से कोई जवाब नहीं आया।",
              "{months} mahine se koi jawaab nahin aaya.",
              "No reply has come for {months} months."),
        ),
        L(
            V("हवा चलने पर चिंगारी निकलती है, यह सब देखते हैं।",
              "Hawa chalne par chingaari nikalti hai, yah sab dekhte hain.",
              "When the wind blows, sparks fly; everybody sees it."),
            V("बरसात में कभी भी गिर सकती है।",
              "Barsaat mein kabhi bhi gir sakti hai.",
              "In the rains it could come down at any time."),
        ),
        OPT(
            V("नीचे से स्कूल के बच्चे रोज़ निकलते हैं।",
              "Neeche se school ke bachche roz nikalte hain.",
              "School children pass underneath it every day."),
            V("{d2} को ज़ोर की हवा चली थी, डर लग गया था।",
              "{d2} ko zor ki hawa chali thi, dar lag gaya tha.",
              "On {d2} there was a strong wind, and it was frightening."),
        ),
        L(
            V("पूरा पेड़ नहीं काटना है, सिर्फ़ एक शाख छाँटनी है।",
              "Poora ped nahin kaatna hai, sirf ek shaakh chhaantni hai.",
              "The whole tree is not to be cut; only one branch needs trimming."),
            V("न हमें छाया से शिकायत है, न पेड़ से।",
              "Na hamein chhaaya se shikaayat hai, na ped se.",
              "We have no complaint about the shade or the tree."),
        ),
        OPT(
            V("वार्ड {ward} के दफ़्तर में दो बार जा {g_chuka} हूँ।",
              "Ward {ward} ke daftar mein do baar ja {g_chuka} hoon.",
              "I have been to the ward {ward} office twice."),
            V("हर बार कहा जाता है कि वन विभाग की अनुमति चाहिए।",
              "Har baar kaha jaata hai ki van vibhaag ki anumati chaahiye.",
              "Every time I am told forest department permission is needed."),
        ),
        OPT(
            V("बिजली विभाग कहता है कि यह नगर निगम का काम है।",
              "Bijli vibhaag kehta hai ki yah nagar nigam ka kaam hai.",
              "The electricity department says it is the corporation's job."),
            V("दोनों एक-दूसरे पर डाल रहे हैं।",
              "Donon ek-doosre par daal rahe hain.",
              "Each is pushing it onto the other."),
        ),
        OPT(
            V("अगर मज़दूर भेज दीजिए, तो हम ख़ुद ख़र्च उठा लेंगे।",
              "Agar mazdoor bhej dijiye, to hum khud kharch utha lenge.",
              "If you send workmen, we will bear the cost ourselves."),
            V("{locality} के लोग मिलकर पैसा दे देंगे।",
              "{locality} ke log milkar paisa de denge.",
              "The people of {locality} will put the money together."),
        ),
        L(
            V("अगर {days} दिन में शाख नहीं कटी, तो कोई हादसा हो जाएगा।",
              "Agar {days} din mein shaakh nahin kati, to koi haadsa ho jaayega.",
              "If the branch is not cut within {days} days, there will be an accident."),
            V("अगर {app} पर अनुमति मिल जाए, तो काम एक दिन का है।",
              "Agar {app} par anumati mil jaaye, to kaam ek din ka hai.",
              "If permission comes on {app}, it is a single day's work."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} पर क्या हुआ।",
              "Kripya {phone} par bata dijiye ki {app} par kya hua.",
              "Please tell me on {phone} what has happened on {app}."),
            V("मज़दूर भेजने से पहले {phone} पर ख़बर कर दीजिए।",
              "Mazdoor bhejne se pehle {phone} par khabar kar dijiye.",
              "Before sending workmen, let me know on {phone}."),
        ),
    ])


def b_encroach(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, locality=S.pick(rng, E.LOCALITY), city=S.pick(rng, E.CITY),
        shop=S.pick(rng, E.SHOP), neighbour=S.person(rng),
        ward=small(rng.randrange(2, 55)),
        feet=small(rng.choice([4, 6, 8, 10])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(2, 12)),
        days=small(rng.choice([7, 10, 15])), **g)


sc_encroach = Scenario(
    "lane_encroachment", "A shop extension narrowing a lane",
    ["places", "numbers", "names", "digits", "negation", "condition"],
    b_encroach,
    [
        L(
            V("{greet}, {name} {g_bol} {locality} से, गली में क़ब्ज़े की शिकायत है।",
              "{greet}, {name} {g_bol} {locality} se, gali mein kabze ki shikaayat hai.",
              "{greet}, this is {name} from {locality}; I have a complaint about an encroachment."),
            V("{greet}, मैं {name} {g_bol}, वार्ड {ward} में {g_rehta} हूँ।",
              "{greet}, main {name} {g_bol}, ward {ward} mein {g_rehta} hoon.",
              "{greet}, this is {name}; I live in ward {ward}."),
            V("{neighbour} ने दुकान {feet} फ़ुट आगे बढ़ा दी है।",
              "{neighbour} ne dukaan {feet} foot aage badha di hai.",
              "{neighbour} has pushed the shop forward by {feet} feet."),
            V("{name} {g_bol}, {d1} को शिकायत {ref} दर्ज करवाई थी।",
              "{name} {g_bol}, {d1} ko shikaayat {ref} darj karvaayi thi.",
              "This is {name}; I registered complaint {ref} on {d1}."),
        ),
        L(
            V("शिकायत संख्या {ref} है और गली वार्ड {ward} में आती है।",
              "Shikaayat sankhya {ref} hai aur gali ward {ward} mein aati hai.",
              "The complaint number is {ref} and the lane falls in ward {ward}."),
            V("{months} महीने से कोई देखने नहीं आया।",
              "{months} mahine se koi dekhne nahin aaya.",
              "For {months} months nobody has come to look."),
        ),
        L(
            V("{feet} फ़ुट निकलने से गली बहुत सँकरी हो गई है।",
              "{feet} foot nikalne se gali bahut sankri ho gayi hai.",
              "With {feet} feet taken, the lane has become very narrow."),
            V("एंबुलेंस या दमकल अंदर नहीं आ पाएगी।",
              "Ambulance ya damkal andar nahin aa paayegi.",
              "An ambulance or fire engine would not get in."),
        ),
        OPT(
            V("{shop} के सामने सामान भी बाहर रखा रहता है।",
              "{shop} ke saamne saamaan bhi baahar rakha rehta hai.",
              "Goods are also kept outside in front of {shop}."),
            V("पैदल निकलना तक मुश्किल हो जाता है।",
              "Paidal nikalna tak mushkil ho jaata hai.",
              "Even walking through becomes difficult."),
        ),
        L(
            V("{neighbour} से हमारा कोई झगड़ा नहीं है।",
              "{neighbour} se hamaara koi jhagda nahin hai.",
              "We have no quarrel with {neighbour}."),
            V("न किसी ने कुछ तोड़ा, न कोई बदतमीज़ी की।",
              "Na kisi ne kuch toda, na koi badtameezi ki.",
              "Nobody has broken anything, and nobody has been rude."),
        ),
        OPT(
            V("गली के सब लोग मिलकर कह चुके हैं।",
              "Gali ke sab log milkar keh chuke hain.",
              "Everyone in the lane has spoken to him together."),
            V("पर वे कहते हैं कि ज़मीन उन्हीं की है।",
              "Par we kehte hain ki zameen unhin ki hai.",
              "But he says the land is his."),
        ),
        OPT(
            V("नक़्शा देख लिया जाए, तो सब साफ़ हो जाएगा।",
              "Naksha dekh liya jaaye, to sab saaf ho jaayega.",
              "If the plan is looked at, everything will be clear."),
            V("{city} के रिकॉर्ड में गली की चौड़ाई दर्ज होगी।",
              "{city} ke record mein gali ki chaudaai darj hogi.",
              "The width of the lane will be recorded in {city}'s records."),
        ),
        OPT(
            V("{d2} को एक बुज़ुर्ग को निकलने में दिक़्क़त हुई थी।",
              "{d2} ko ek buzurg ko nikalne mein dikkat hui thi.",
              "On {d2} an elderly man had trouble getting through."),
            V("उसी दिन सबने मिलकर लिखने का तय किया था।",
              "Usi din sabne milkar likhne ka tay kiya tha.",
              "That day we all decided together to write in."),
        ),
        L(
            V("अगर {days} दिन में कोई नहीं आया, तो हम ऊपर शिकायत करेंगे।",
              "Agar {days} din mein koi nahin aaya, to hum oopar shikaayat karenge.",
              "If nobody comes within {days} days, we will complain higher up."),
            V("अगर नाप करवा ली जाए, तो झगड़ा ही ख़त्म हो जाएगा।",
              "Agar naap karva li jaaye, to jhagda hi khatm ho jaayega.",
              "If a measurement is taken, the dispute will end altogether."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर कब आएँगे।",
              "Kripya {phone} par bata dijiye ki {ref} par kab aayenge.",
              "Please tell me on {phone} when you will come for {ref}."),
            V("नाप से पहले {phone} पर ख़बर कर दीजिए।",
              "Naap se pehle {phone} par khabar kar dijiye.",
              "Before the measurement, let me know on {phone}."),
        ),
    ])


def b_park(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, locality=S.pick(rng, E.LOCALITY), city=S.pick(rng, E.CITY),
        apartment=S.pick(rng, E.APARTMENT),
        ward=small(rng.randrange(2, 55)),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        cost=rupees(rng.choice([8000, 15000, 25000])),
        houses=small(rng.choice([20, 35, 60, 90])),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(3, 16)),
        days=small(rng.choice([7, 10, 15])), **g)


sc_park = Scenario(
    "park_upkeep", "A neighbourhood park left unlit and unkept",
    ["places", "numbers", "amounts", "digits", "negation", "condition"],
    b_park,
    [
        L(
            V("{greet}, {name} {g_bol} {locality} से, पार्क की हालत ख़राब है।",
              "{greet}, {name} {g_bol} {locality} se, park ki haalat kharaab hai.",
              "{greet}, this is {name} from {locality}; the park is in a bad state."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, वार्ड {ward} में है।",
              "{greet}, main {name} {g_bol} {apartment} se, ward {ward} mein hai.",
              "{greet}, this is {name} from {apartment}, which is in ward {ward}."),
            V("{months} महीने से न सफ़ाई हुई, न बत्ती जली।",
              "{months} mahine se na safaai hui, na batti jali.",
              "For {months} months there has been no cleaning and no light."),
            V("{name} {g_bol}, {d1} को शिकायत {ref} दर्ज करवाई थी।",
              "{name} {g_bol}, {d1} ko shikaayat {ref} darj karvaayi thi.",
              "This is {name}; I registered complaint {ref} on {d1}."),
        ),
        L(
            V("शिकायत संख्या {ref} है और पार्क वार्ड {ward} में है।",
              "Shikaayat sankhya {ref} hai aur park ward {ward} mein hai.",
              "The complaint number is {ref} and the park is in ward {ward}."),
            V("आसपास के {houses} घर इसी पार्क में आते हैं।",
              "Aaspaas ke {houses} ghar isi park mein aate hain.",
              "The {houses} houses around use this same park."),
        ),
        L(
            V("झूले टूटे पड़े हैं, बच्चे खेल नहीं पाते।",
              "Jhoole toote pade hain, bachche khel nahin paate.",
              "The swings are broken, and the children cannot play."),
            V("शाम के बाद अँधेरे में कोई जाता ही नहीं।",
              "Shaam ke baad andhere mein koi jaata hi nahin.",
              "After dark nobody goes there at all."),
        ),
        OPT(
            V("बुज़ुर्ग लोग सुबह टहलने जाते थे, अब वह भी बंद है।",
              "Buzurg log subah tehalne jaate the, ab wah bhi band hai.",
              "Elderly people used to walk there in the morning; that too has stopped."),
            V("घास इतनी बढ़ गई है कि साँप का डर रहता है।",
              "Ghaas itni badh gayi hai ki saanp ka dar rehta hai.",
              "The grass has grown so high that there is fear of snakes."),
        ),
        L(
            V("हमने न कभी कुछ तोड़ा, न कूड़ा डाला।",
              "Humne na kabhi kuch toda, na kooda daala.",
              "We have never broken anything, nor thrown rubbish there."),
            V("{locality} के लोग ख़ुद भी सफ़ाई करवा चुके हैं।",
              "{locality} ke log khud bhi safaai karva chuke hain.",
              "The people of {locality} have even had it cleaned themselves."),
        ),
        OPT(
            V("एक बार {cost} चंदा जोड़कर मरम्मत करवाई थी।",
              "Ek baar {cost} chanda jodkar marammat karvaai thi.",
              "Once we collected {cost} between us and had repairs done."),
            V("पर हर बार हम ही करें, यह ठीक नहीं लगता।",
              "Par har baar hum hi karen, yah theek nahin lagta.",
              "But doing it ourselves every time does not seem right."),
        ),
        OPT(
            V("वार्ड {ward} के दफ़्तर में तीन बार लिख {g_chuka} हूँ।",
              "Ward {ward} ke daftar mein teen baar likh {g_chuka} hoon.",
              "I have written to the ward {ward} office three times."),
            V("हर बार नई शिकायत संख्या दे दी जाती है।",
              "Har baar nayi shikaayat sankhya de di jaati hai.",
              "Every time a new complaint number is given."),
        ),
        OPT(
            V("{city} में बाक़ी पार्कों की देखभाल होती है।",
              "{city} mein baaki parkon ki dekhbhaal hoti hai.",
              "The other parks in {city} are looked after."),
            V("हमारा ही क्यों छूट जाता है, यह समझ नहीं आता।",
              "Hamaara hi kyon chhoot jaata hai, yah samajh nahin aata.",
              "Why only ours is left out, I do not understand."),
        ),
        L(
            V("अगर {days} दिन में कुछ नहीं हुआ, तो हम सब दफ़्तर आएँगे।",
              "Agar {days} din mein kuch nahin hua, to hum sab daftar aayenge.",
              "If nothing happens within {days} days, we will all come to the office."),
            V("अगर बत्ती और सफ़ाई हो जाए, तो {d2} से बच्चे फिर खेलने लगेंगे।",
              "Agar batti aur safaai ho jaaye, to {d2} se bachche phir khelne lagenge.",
              "If the lights and cleaning are done, the children will play again from {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या किया जाएगा।",
              "Kripya {phone} par bata dijiye ki {ref} par kya kiya jaayega.",
              "Please tell me on {phone} what will be done about {ref}."),
            V("आदमी भेजने से पहले {phone} पर ख़बर कर दीजिए।",
              "Aadmi bhejne se pehle {phone} par khabar kar dijiye.",
              "Before sending men, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_strays, sc_tree, sc_encroach, sc_park]
