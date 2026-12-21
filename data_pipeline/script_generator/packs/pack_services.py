# Weddings, catering, photography and home services.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, digits, num, small, weekday


# --------------------------------------------------------------------------
# A wedding catering order
# --------------------------------------------------------------------------

def b_catering(rng):
    name, g, _ = S.gendered(rng)
    guests = rng.choice([250, 300, 350, 400, 450, 500])
    plate = rng.choice([450, 550, 650, 750, 850])
    advance = rng.choice([25000, 50000, 75000, 100000])
    d1 = S.a_date(rng)
    return dict(
        name=name, caterer=S.pick(rng, E.SHOP), city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY), guests=num(guests), plate=num(plate),
        total=num(guests * plate), advance=num(advance),
        dish1=S.pick(rng, E.DISH), dish2=S.pick(rng, E.DISH),
        sweet1=S.pick(rng, E.SWEET), sweet2=S.pick(rng, E.SWEET),
        d1=d1, time=clock(rng.choice([7, 8, 9]), rng.choice([0, 30]), "raat"),
        phone=S.phone(rng), days=small(rng.choice([2, 3, 5])), **g)


sc_catering = Scenario(
    "wedding_catering", "Confirming a wedding catering order",
    ["services", "amounts", "dates", "negation", "condition", "self-correction"],
    b_catering,
    [
        L(
            V("हाँ भैया, मैं {name} {g_bol}, शादी के खाने का ऑर्डर कन्फ़र्म करना था।",
              "Haan bhaiya, main {name} {g_bol}, shaadi ke khaane ka order confirm karna tha.",
              "Yes, this is {name}; I wanted to confirm the order for the wedding food."),
            V("{greet}, {name} {g_bol} {locality} से, {caterer} से बात करनी थी।",
              "{greet}, {name} {g_bol} {locality} se, {caterer} se baat karni thi.",
              "{greet}, this is {name} from {locality}; I wanted to speak to {caterer}."),
        ),
        L(
            V("शादी {d1} को है, और मेहमान लगभग {guests} होंगे।",
              "Shaadi {d1} ko hai, aur mehmaan lagbhag {guests} honge.",
              "The wedding is on {d1}, and there will be about {guests} guests."),
            V("{d1} की शादी है, खाना {time} से शुरू होगा।",
              "{d1} ki shaadi hai, khaana {time} se shuru hoga.",
              "The wedding is on {d1}, and the food will start at {time}."),
        ),
        L(
            V("मेन्यू में {dish1} और {dish2} रहेगी, पर मशरूम वाली डिश हटा दीजिए।",
              "Menu mein {dish1} aur {dish2} rahegi, par mushroom waali dish hata dijiye.",
              "The menu will have {dish1} and {dish2}, but please remove the mushroom dish."),
            V("{dish1} ज़रूर रखिए, और {dish2} भी, बाक़ी आप तय कर लीजिए।",
              "{dish1} zaroor rakhiye, aur {dish2} bhi, baaki aap tay kar lijiye.",
              "Do keep {dish1}, and {dish2} as well; you can decide the rest."),
        ),
        L(
            V("मीठे में {sweet1} रखना है, अरे नहीं, {sweet2}, {sweet1} तो पिछली बार भी थे।",
              "Meethe mein {sweet1} rakhna hai, are nahin, {sweet2}, {sweet1} to pichhli baar bhi the.",
              "For the sweet, keep {sweet1} — oh no, {sweet2}; we had {sweet1} last time as well."),
            V("{sweet2} और {sweet1} दोनों रख दीजिए, मेहमान {guests} हैं आख़िर।",
              "{sweet2} aur {sweet1} dono rakh dijiye, mehmaan {guests} hain aakhir.",
              "Keep both {sweet2} and {sweet1}; after all there are {guests} guests."),
        ),
        L(
            V("आपने प्रति प्लेट {plate} बताया था, तो {d1} के लिए कुल {total} बनता है।",
              "Aapne prati plate {plate} bataaya tha, to {d1} ke liye kul {total} banta hai.",
              "You had said {plate} per plate, so for {d1} the total comes to {total}."),
            V("{d1} को {guests} लोगों का {plate} के हिसाब से {total} हुआ, ये ठीक है न?",
              "{d1} ko {guests} logon ka {plate} ke hisaab se {total} hua, ye theek hai na?",
              "For {guests} people on {d1}, at {plate} a plate it comes to {total} — is that right?"),
        ),
        OPT(
            V("{total} में जीएसटी शामिल है या अलग से लगेगा, ये बिल में साफ़ लिख दीजिए।",
              "{total} mein GST shaamil hai ya alag se lagega, ye bill mein saaf likh dijiye.",
              "Whether GST is included in the {total} or charged on top, please write it clearly on the bill."),
            V("{total} में पानी और बैठने का इंतज़ाम शामिल है या नहीं?",
              "{total} mein paani aur baithne ka intezaam shaamil hai ya nahin?",
              "Does the {total} include the water and the seating arrangement or not?"),
        ),
        OPT(
            V("{advance} एडवांस मैं आज ट्रांसफ़र कर {g_dunga}, बाक़ी शादी के बाद।",
              "{advance} advance main aaj transfer kar {g_dunga}, baaki shaadi ke baad.",
              "I will transfer the advance of {advance} today, and the rest after the wedding."),
            V("एडवांस {advance} से ज़्यादा नहीं दे {g_sakta}, ये पहले ही बता {g_deta} हूँ।",
              "Advance {advance} se zyaada nahin de {g_sakta}, ye pehle hi bata {g_deta} hoon.",
              "I cannot give more than {advance} as advance; I am telling you in advance."),
        ),
        OPT(
            V("और {dish1} में प्याज़ लहसुन बिल्कुल नहीं डालना है, ये बात पक्की कर लीजिए।",
              "Aur {dish1} mein pyaaz lehsun bilkul nahin daalna hai, ye baat pakki kar lijiye.",
              "And no onion or garlic at all is to go into the {dish1}; please make that definite."),
            V("न बाहर का तेल चलेगा, न बासी सामान, {guests} मेहमानों का सवाल है।",
              "Na baahar ka tel chalega, na baasi saamaan, {guests} mehmaanon ka sawaal hai.",
              "No outside oil and nothing stale will do; it is a question of {guests} guests."),
        ),
        L(
            V("अगर {days} दिन में लिखित मेन्यू नहीं मिला, तो मैं दूसरा कैटरर देख {g_lunga}।",
              "Agar {days} din mein likhit menu nahin mila, to main doosra caterer dekh {g_lunga}.",
              "If I do not get the menu in writing within {days} days, I will look at another caterer."),
            V("कृपया {phone} पर पूरा ब्यौरा भेज दीजिए, मैं देखकर कन्फ़र्म कर {g_dunga}।",
              "Kripya {phone} par poora byora bhej dijiye, main dekhkar confirm kar {g_dunga}.",
              "Please send the full details to {phone}; I will look at them and confirm."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A tent and lighting booking
# --------------------------------------------------------------------------

def b_tent(rng):
    name, g, _ = S.gendered(rng)
    quoted = rng.randrange(25, 150) * 1000
    advance = int(quoted * rng.choice([0.2, 0.3, 0.4]) // 1000) * 1000
    d1, d2 = S.two_dates(rng, 2, 10)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), locality=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY), quoted=num(quoted), advance=num(advance),
        left=num(quoted - advance), chairs=num(rng.choice([200, 300, 400, 500])),
        d1=d1, d2=d2,
        time=clock(rng.choice([8, 9, 10]), rng.choice([0, 30]), "subah"),
        phone=S.phone(rng), days=small(rng.choice([1, 2, 3])),
        owner=S.person(rng, "m"), guests=num(rng.randrange(15, 61) * 10), **g)


sc_tent = Scenario(
    "tent_booking", "A tent and lighting booking before a function",
    ["services", "amounts", "times", "negation", "condition", "self-correction"],
    b_tent,
    [
        L(
            V("{greet} {owner} जी, मैं {name} {g_bol}, टेंट की बुकिंग के बारे में।",
              "{greet} {owner} ji, main {name} {g_bol}, tent ki booking ke baare mein.",
              "{greet} {owner}, this is {name}, calling about the tent booking."),
            V("{greet}, {name} {g_bol} {locality} से, {shop} से टेंट बुक किया था।",
              "{greet}, {name} {g_bol} {locality} se, {shop} se tent book kiya tha.",
              "{greet}, this is {name} from {locality}; I had booked a tent from {shop}."),
        ),
        L(
            V("कार्यक्रम {d1} को है, और {guests} लोग आने हैं।",
              "Kaaryakram {d1} ko hai, aur {guests} log aane hain.",
              "The function is on {d1}, and {guests} people are to come."),
            V("{d1} का फ़ंक्शन है, {locality} वाले घर के सामने लगेगा।",
              "{d1} ka function hai, {locality} waale ghar ke saamne lagega.",
              "The function is on {d1}; it will be set up in front of the house in {locality}."),
        ),
        L(
            V("आपने {quoted} में सब कुछ तय किया था, टेंट, लाइट और स्टेज।",
              "Aapne {quoted} mein sab kuch tay kiya tha, tent, light aur stage.",
              "You had settled everything at {quoted} — the tent, the lights and the stage."),
            V("रेट {quoted} नहीं, सॉरी, {quoted} ही तय हुआ था, {d2} को बात हुई थी।",
              "Rate {quoted} nahin, sorry, {quoted} hi tay hua tha, {d2} ko baat hui thi.",
              "The rate is not {quoted} — sorry, {quoted} is what was agreed, when we spoke on {d2}."),
        ),
        L(
            V("कुर्सियाँ {chairs} चाहिए, और {quoted} में पानी के लिए अलग काउंटर भी।",
              "Kursiyaan {chairs} chaahiye, aur {quoted} mein paani ke liye alag counter bhi.",
              "I need {chairs} chairs, and within the {quoted} a separate counter for water as well."),
            V("{chairs} कुर्सियों से कम नहीं चलेगा, {d2} को पिछली बार कम पड़ गई थीं।",
              "{chairs} kursiyon se kam nahin chalega, {d2} ko pichhli baar kam pad gayi theen.",
              "Fewer than {chairs} chairs will not do; on {d2} last time they fell short."),
        ),
        L(
            V("सामान {d1} की सुबह {time} तक लग जाना चाहिए।",
              "Saamaan {d1} ki subah {time} tak lag jaana chaahiye.",
              "The setting up should be finished by {time} on the morning of {d1}."),
            V("न {time} के बाद आइएगा, न आधा सामान भेजिएगा।",
              "Na {time} ke baad aaiyega, na aadha saamaan bhejiyega.",
              "Please do not come after {time}, and do not send half the material."),
        ),
        OPT(
            V("{advance} मैं {d2} को दे {g_chuka} हूँ, बाक़ी {left} काम के बाद।",
              "{advance} main {d2} ko de {g_chuka} hoon, baaki {left} kaam ke baad.",
              "I have already paid {advance} on {d2}; the remaining {left} will come after the work."),
            V("{left} उसी दिन दे {g_dunga}, पर काम पूरा होना चाहिए।",
              "{left} usi din de {g_dunga}, par kaam poora hona chaahiye.",
              "I will pay the {left} the same day, but the work must be complete."),
        ),
        OPT(
            V("जनरेटर का इंतज़ाम भी आपके ज़िम्मे है, ये {d2} को तय हुआ था।",
              "Generator ka intezaam bhi aapke zimme hai, ye {d2} ko tay hua tha.",
              "Arranging the generator is also your responsibility; that was settled on {d2}."),
            V("{d1} को बारिश का मौसम रहेगा, इसलिए वाटरप्रूफ़ कपड़ा ही लगाइएगा।",
              "{d1} ko baarish ka mausam rahega, isliye waterproof kapda hi lagaaiyega.",
              "It will be the rainy season on {d1}, so please put up waterproof cloth only."),
        ),
        OPT(
            V("{guests} लोगों के हिसाब से पार्किंग की जगह भी छोड़नी है।",
              "{guests} logon ke hisaab se parking ki jagah bhi chhodni hai.",
              "Space for parking also has to be left, going by {guests} people."),
            V("{quoted} में स्टेज की सजावट सादी ही रखिए, ज़्यादा भड़कीली नहीं चाहिए।",
              "{quoted} mein stage ki sajaavat saadi hi rakhiye, zyaada bhadkeeli nahin chaahiye.",
              "Within the {quoted}, keep the stage decoration simple; I do not want anything gaudy."),
        ),
        L(
            V("अगर {days} दिन में कन्फ़र्मेशन नहीं मिला, तो मैं दूसरा टेंट वाला देख {g_lunga}।",
              "Agar {days} din mein confirmation nahin mila, to main doosra tent waala dekh {g_lunga}.",
              "If I do not get a confirmation within {days} days, I will look for another tent supplier."),
            V("कृपया {phone} पर लिस्ट भेज दीजिए कि क्या-क्या आ रहा है।",
              "Kripya {phone} par list bhej dijiye ki kya-kya aa raha hai.",
              "Please send a list to {phone} of exactly what is coming."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A photographer who has not delivered the album
# --------------------------------------------------------------------------

def b_photo(rng):
    name, g, _ = S.gendered(rng)
    total = rng.randrange(15, 90) * 1000
    paid = int(total * rng.choice([0.5, 0.6, 0.7]) // 1000) * 1000
    d1, d2 = S.two_dates(rng, 25, 60)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY), total=num(total), paid=num(paid),
        left=num(total - paid), d1=d1, d2=d2,
        albums=small(rng.randrange(2, 7)),
        photos=num(rng.choice([150, 200, 250, 300])),
        months=small(rng.randrange(2, 13)), phone=S.phone(rng),
        photographer=S.person(rng, "m"),
        days=small(rng.choice([5, 7, 10])), **g)


sc_photo = Scenario(
    "photographer", "A wedding album that never arrived",
    ["services", "amounts", "dates", "negation", "condition", "self-correction"],
    b_photo,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, शादी की एलबम अब तक नहीं मिली।",
              "{greet}, main {name} {g_bol}, shaadi ki album ab tak nahin mili.",
              "{greet}, this is {name}; the wedding album has still not come."),
            V("{greet} {photographer} जी, {name} {g_bol} {locality} से, फ़ोटो का काम अटका है।",
              "{greet} {photographer} ji, {name} {g_bol} {locality} se, photo ka kaam atka hai.",
              "{greet} {photographer}, this is {name} from {locality}; the photography work is stuck."),
        ),
        L(
            V("शादी {d1} को हुई थी, और आपने {months} महीने का समय लिया था।",
              "Shaadi {d1} ko hui thi, aur aapne {months} mahine ka samay liya tha.",
              "The wedding was on {d1}, and you had taken {months} months."),
            V("{d1} से {months} महीने हो चुके हैं, और काम वहीं का वहीं है।",
              "{d1} se {months} mahine ho chuke hain, aur kaam wahin ka wahin hai.",
              "{months} months have passed since {d1}, and the work is exactly where it was."),
        ),
        L(
            V("पैकेज {total} का था, जिसमें {albums} एलबम और वीडियो शामिल थे।",
              "Package {total} ka tha, jismein {albums} album aur video shaamil the.",
              "The package was {total}, which included {albums} albums and the video."),
            V("{total} में {photos} फ़ोटो और {albums} एलबम तय हुआ थे।",
              "{total} mein {photos} photo aur {albums} album tay hua the.",
              "The {total} covered {photos} photographs and {albums} albums."),
        ),
        L(
            V("मैं {paid} दे {g_chuka} हूँ, बाक़ी {left} एलबम मिलने पर देना था।",
              "Main {paid} de {g_chuka} hoon, baaki {left} album milne par dena tha.",
              "I have already paid {paid}; the remaining {left} was to be paid on delivery of the album."),
            V("{paid} ले लिए, सॉरी, {paid} ही लिए थे आपने, और काम अधूरा है।",
              "{paid} le liye, sorry, {paid} hi liye the aapne, aur kaam adhoora hai.",
              "You took {paid} — sorry, {paid} is what you took — and the work is unfinished."),
        ),
        L(
            V("{d2} को आपने कहा था कि हफ़्ते भर में दे देंगे, पर नहीं दिया।",
              "{d2} ko aapne kaha tha ki hafte bhar mein de denge, par nahin diya.",
              "On {d2} you said you would give it within a week, but you did not."),
            V("न फ़ोन उठता है, न {d2} के बाद कोई जवाब आया।",
              "Na phone uthta hai, na {d2} ke baad koi jawaab aaya.",
              "The phone is not answered, and no reply has come since {d2}."),
        ),
        OPT(
            V("कम से कम {photos} फ़ोटो का सॉफ़्ट कॉपी तो दे दीजिए।",
              "Kam se kam {photos} photo ka soft copy to de dijiye.",
              "At least give me the soft copy of the {photos} photographs."),
            V("घर के बड़े {d1} से रोज़ पूछते हैं, और मेरे पास कोई जवाब नहीं है।",
              "Ghar ke bade {d1} se roz poochte hain, aur mere paas koi jawaab nahin hai.",
              "The elders at home have been asking every day since {d1}, and I have no answer for them."),
        ),
        OPT(
            V("मैंने न एलबम का डिज़ाइन बदलवाया, न {photos} से ज़्यादा फ़ोटो माँगी।",
              "Maine na album ka design badalvaaya, na {photos} se zyaada photo maangi.",
              "I did not have the album design changed, nor did I ask for more than {photos} photographs."),
            V("{albums} एलबम ही चाहिए, उससे ज़्यादा कुछ नहीं माँग {g_raha} हूँ।",
              "{albums} album hi chaahiye, usse zyaada kuch nahin maang {g_raha} hoon.",
              "I want just the {albums} albums; I am not asking for anything more than that."),
        ),
        OPT(
            V("अगर काम नहीं हो सकता तो {paid} वापस कर दीजिए, मामला ख़त्म।",
              "Agar kaam nahin ho sakta to {paid} waapas kar dijiye, maamla khatam.",
              "If the work cannot be done, return the {paid} and let the matter end."),
            V("{shop} के नाम पर ही पूरा पेमेंट हुआ था, रसीद भी है।",
              "{shop} ke naam par hi poora payment hua tha, raseed bhi hai.",
              "The whole payment was made in the name of {shop}, and I have the receipt."),
        ),
        L(
            V("अगर {days} दिन में एलबम नहीं मिली, तो मैं उपभोक्ता फ़ोरम में {g_jaunga}।",
              "Agar {days} din mein album nahin mili, to main upbhokta forum mein {g_jaunga}.",
              "If the album does not come within {days} days, I will go to the consumer forum."),
            V("{days} दिन में तारीख़ बता दीजिए, {phone} पर मैसेज भेज दीजिए।",
              "{days} din mein taareekh bata dijiye, {phone} par message bhej dijiye.",
              "Please give me a date within {days} days and send a message to {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A sweets order for a function
# --------------------------------------------------------------------------

def b_sweets(rng):
    name, g, _ = S.gendered(rng)
    kg = rng.choice([10, 15, 20, 25, 30])
    rate = rng.choice([450, 550, 650, 800])
    d1 = S.a_date(rng)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), locality=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY), kg=small(kg), rate=num(rate),
        total=num(kg * rate), sweet1=S.pick(rng, E.SWEET),
        sweet2=S.pick(rng, E.SWEET), d1=d1,
        time=clock(rng.choice([9, 10, 11, 4]), rng.choice([0, 30]),
                   rng.choice(["subah", "shaam"])),
        boxes=small(rng.choice([20, 30, 40, 50])), phone=S.phone(rng),
        days=small(rng.choice([1, 2, 3])),
        advance=num(rng.choice([2000, 3000, 5000])), **g)


sc_sweets = Scenario(
    "sweets_order", "A sweets order for a function",
    ["services", "amounts", "times", "negation", "condition", "self-correction"],
    b_sweets,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {locality} से, मिठाई का ऑर्डर देना था।",
              "{greet}, main {name} {g_bol} {locality} se, mithaai ka order dena tha.",
              "{greet}, this is {name} from {locality}; I wanted to place an order for sweets."),
            V("{greet}, {name} {g_bol}, {shop} से मिठाई लेनी है {d1} को।",
              "{greet}, {name} {g_bol}, {shop} se mithaai leni hai {d1} ko.",
              "{greet}, this is {name}; I need sweets from {shop} on {d1}."),
        ),
        L(
            V("मुझे {kg} किलो {sweet1} चाहिए, {d1} की सुबह तक।",
              "Mujhe {kg} kilo {sweet1} chaahiye, {d1} ki subah tak.",
              "I need {kg} kilos of {sweet1}, by the morning of {d1}."),
            V("{sweet1} नहीं, अरे सॉरी, {sweet2} चाहिए, {kg} किलो।",
              "{sweet1} nahin, are sorry, {sweet2} chaahiye, {kg} kilo.",
              "Not {sweet1} — oh sorry, I need {sweet2}, {kg} kilos."),
        ),
        L(
            V("रेट {rate} किलो बताया था, तो {d1} के ऑर्डर का {total} बनता है।",
              "Rate {rate} kilo bataaya tha, to {d1} ke order ka {total} banta hai.",
              "You had said {rate} a kilo, so the order for {d1} comes to {total}."),
            V("{total} में डिब्बे भी शामिल हैं या अलग से लगेंगे, {d1} से पहले बता दीजिए?",
              "{total} mein dibbe bhi shaamil hain ya alag se lagenge, {d1} se pehle bata dijiye?",
              "Does the {total} include the boxes, or are they extra — could you tell me before {d1}?"),
        ),
        L(
            V("{d1} को {boxes} डिब्बे अलग से पैक करवाने हैं, मेहमानों को देने के लिए।",
              "{d1} ko {boxes} dibbe alag se pack karvaane hain, mehmaanon ko dene ke liye.",
              "For {d1} I need {boxes} boxes packed separately, to give to the guests."),
            V("हर डिब्बे में बराबर मिठाई हो, {total} देकर {boxes} डिब्बों में फ़र्क़ नहीं चाहिए।",
              "Har dibbe mein baraabar mithaai ho, {total} dekar {boxes} dibbon mein farq nahin chaahiye.",
              "Each box should be equal; having paid {total} I do not want any difference among the {boxes} boxes."),
        ),
        L(
            V("डिलीवरी {time} तक हो जानी चाहिए, उसके बाद काम नहीं आएगी।",
              "Delivery {time} tak ho jaani chaahiye, uske baad kaam nahin aayegi.",
              "The delivery must be done by {time}; after that it will be of no use."),
            V("न बासी माल चलेगा, न {d1} से पहले की बनी मिठाई।",
              "Na baasi maal chalega, na {d1} se pehle ki bani mithaai.",
              "Nothing stale will do, nor sweets made before {d1}."),
        ),
        OPT(
            V("{advance} एडवांस आज दे {g_dunga}, बाक़ी डिलीवरी पर।",
              "{advance} advance aaj de {g_dunga}, baaki delivery par.",
              "I will give {advance} as advance today, and the rest on delivery."),
            V("पेमेंट ऑनलाइन कर {g_dunga}, पर बिल {total} का पूरा चाहिए।",
              "Payment online kar {g_dunga}, par bill {total} ka poora chaahiye.",
              "I will pay online, but I want a full bill for {total}."),
        ),
        OPT(
            V("{sweet2} पर चाँदी का वर्क़ मत लगाइएगा, घर में बुज़ुर्ग मना करते हैं।",
              "{sweet2} par chaandi ka warq mat lagaaiyega, ghar mein buzurg mana karte hain.",
              "Please do not put silver leaf on the {sweet2}; the elders at home do not allow it."),
            V("{sweet2} में मेवा ठीक से डालिएगा, पिछली बार कम था।",
              "{sweet2} mein mewa theek se daaliyega, pichhli baar kam tha.",
              "Please put the dry fruit properly in the {sweet2}; last time it was short."),
        ),
        OPT(
            V("{locality} तक डिलीवरी हो जाएगी या मुझे ख़ुद आना पड़ेगा?",
              "{locality} tak delivery ho jaayegi ya mujhe khud aana padega?",
              "Will delivery come to {locality}, or will I have to come myself?"),
            V("अगर {kg} किलो एक साथ मुश्किल है तो बता दीजिए अभी।",
              "Agar {kg} kilo ek saath mushkil hai to bata dijiye abhi.",
              "If {kg} kilos at one go is difficult, please tell me now."),
        ),
        L(
            V("अगर {days} दिन में कन्फ़र्म नहीं हुआ, तो मैं कहीं और से ले {g_lunga}।",
              "Agar {days} din mein confirm nahin hua, to main kahin aur se le {g_lunga}.",
              "If it is not confirmed within {days} days, I will get them from somewhere else."),
            V("कृपया {phone} पर ऑर्डर की पर्ची भेज दीजिए।",
              "Kripya {phone} par order ki parchi bhej dijiye.",
              "Please send the order slip to {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# An air-conditioner service that made things worse
# --------------------------------------------------------------------------

def b_ac(rng):
    name, g, _ = S.gendered(rng)
    charge = rng.randrange(4, 30) * 100
    gas = rng.randrange(15, 40) * 100
    d1, d2 = S.two_dates(rng, 2, 12)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), locality=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY), charge=num(charge), gas=num(gas),
        total=num(charge + gas), d1=d1, d2=d2,
        tech=S.person(rng, "m"), phone=S.phone(rng),
        ton=small(rng.choice([1, 2])),
        rooms=small(rng.randrange(1, 7)),
        days=small(rng.choice([1, 2, 3])),
        bill=S.alpha_code(rng, 2, 5, [2, 3, 2]), **g)


sc_ac = Scenario(
    "ac_service", "An air-conditioner service that made it worse",
    ["services", "amounts", "negation", "condition", "self-correction"],
    b_ac,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {locality} से, एसी सर्विस के बाद और ख़राब हो गया।",
              "{greet}, main {name} {g_bol} {locality} se, AC service ke baad aur kharaab ho gaya.",
              "{greet}, this is {name} from {locality}; the air conditioner got worse after the service."),
            V("{greet}, {name} {g_bol}, {shop} से एसी की सर्विस करवाई थी।",
              "{greet}, {name} {g_bol}, {shop} se AC ki service karvaayi thi.",
              "{greet}, this is {name}; I had the air conditioner serviced by {shop}."),
        ),
        L(
            V("{d1} को आपका आदमी {tech} आया था और {total} ले गया।",
              "{d1} ko aapka aadmi {tech} aaya tha aur {total} le gaya.",
              "On {d1} your man {tech} came and took {total}."),
            V("सर्विस चार्ज {charge} था और गैस के {gas} अलग से लिए गए।",
              "Service charge {charge} tha aur gas ke {gas} alag se liye gaye.",
              "The service charge was {charge}, and {gas} was taken separately for the gas."),
        ),
        L(
            V("{bill} वाली मशीन {ton} टन की है, और {rooms} कमरों में से एक में लगी है।",
              "{bill} waali machine {ton} ton ki hai, aur {rooms} kamron mein se ek mein lagi hai.",
              "The machine on bill {bill} is {ton} ton, installed in one of the {rooms} rooms."),
            V("मशीन {ton} टन की है, {d1} से पहले ठीक चल रही थी, बस आवाज़ करती थी।",
              "Machine {ton} ton ki hai, {d1} se pehle theek chal rahi thi, bas aawaaz karti thi.",
              "The machine is {ton} ton; before {d1} it ran fine, it just made a noise."),
        ),
        L(
            V("अब {d2} से ठंडा बिल्कुल नहीं कर रहा, और पानी भी टपक रहा है।",
              "Ab {d2} se thanda bilkul nahin kar raha, aur paani bhi tapak raha hai.",
              "Now, since {d2}, it does not cool at all, and water is dripping as well."),
            V("{d2} को चलाया तो सीधे बंद हो गया, पहले ऐसा कभी नहीं हुआ।",
              "{d2} ko chalaaya to seedhe band ho gaya, pehle aisa kabhi nahin hua.",
              "When I ran it on {d2} it shut down straight away; that had never happened before."),
        ),
        L(
            V("मैंने न रिमोट से कुछ छेड़ा, न {d1} के बाद किसी और से हाथ लगवाया।",
              "Maine na remote se kuch chheda, na {d1} ke baad kisi aur se haath lagvaaya.",
              "I have not touched anything on the remote, nor let anyone else handle it since {d1}."),
            V("न वोल्टेज की दिक़्क़त है, न {rooms} कमरों में और कुछ ख़राब है।",
              "Na voltage ki dikkat hai, na {rooms} kamron mein aur kuch kharaab hai.",
              "There is no voltage problem, and nothing else in the {rooms} rooms is faulty."),
        ),
        OPT(
            V("{tech} जी ने कहा था कि अब पूरे सीज़न दिक़्क़त नहीं आएगी।",
              "{tech} ji ne kaha tha ki ab poore season dikkat nahin aayegi.",
              "{tech} had said there would be no trouble for the whole season."),
            V("बिल नंबर {bill} है, उसमें गैस के {gas} साफ़ लिखे हैं।",
              "Bill number {bill} hai, usmein gas ke {gas} saaf likhe hain.",
              "The bill number is {bill}, and the {gas} for the gas is clearly written on it."),
        ),
        OPT(
            V("{d2} से गर्मी बहुत है, और घर में छोटे बच्चे हैं।",
              "{d2} se garmi bahut hai, aur ghar mein chhote bachche hain.",
              "It has been very hot since {d2}, and there are small children at home."),
            V("{d1} से अब तक दो रातें बिना एसी के कटी हैं।",
              "{d1} se ab tak do raatein bina AC ke kati hain.",
              "Since {d1} two nights have gone without the air conditioner."),
        ),
        OPT(
            V("अगर गैस ठीक से नहीं भरी तो {gas} किस बात के लिए लिए?",
              "Agar gas theek se nahin bhari to {gas} kis baat ke liye liye?",
              "If the gas was not filled properly, what was the {gas} taken for?"),
            V("मैं दोबारा पैसे नहीं {g_dunga}, {total} एक बार दे {g_chuka} हूँ।",
              "Main dobaara paise nahin {g_dunga}, {total} ek baar de {g_chuka} hoon.",
              "I will not pay again; I have already paid {total} once."),
        ),
        L(
            V("अगर {days} दिन में ठीक नहीं हुआ, तो मैं {total} वापस माँग {g_lunga}।",
              "Agar {days} din mein theek nahin hua, to main {total} waapas maang {g_lunga}.",
              "If it is not fixed within {days} days, I will ask for the {total} back."),
            V("{days} दिन में {tech} जी को भेजिए और {phone} पर टाइम बता दीजिए।",
              "{days} din mein {tech} ji ko bhejiye aur {phone} par time bata dijiye.",
              "Please send {tech} within {days} days and tell me the time on {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A plumber for a leak that keeps coming back
# --------------------------------------------------------------------------

def b_plumber(rng):
    name, g, _ = S.gendered(rng)
    charge = rng.randrange(3, 25) * 100
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, apt=S.pick(rng, E.APARTMENT), locality=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY), charge=num(charge),
        flat=S.numeric_code(rng, 3), d1=d1, d2=d2,
        plumber=S.person(rng, "m"), phone=S.phone(rng),
        time=clock(rng.choice([10, 11, 4, 5]), rng.choice([0, 30]),
                   rng.choice(["subah", "shaam"])),
        days=small(rng.choice([1, 2, 3])),
        neighbour=S.person(rng),
        weeks=small(rng.randrange(2, 14)), **g)


sc_plumber = Scenario(
    "plumber_visit", "A leak that keeps coming back after repair",
    ["services", "amounts", "times", "negation", "condition", "self-correction"],
    b_plumber,
    [
        L(
            V("{greet} {plumber} जी, मैं {name} {g_bol}, पानी का लीकेज फिर शुरू हो गया।",
              "{greet} {plumber} ji, main {name} {g_bol}, paani ka leakage phir shuru ho gaya.",
              "{greet} {plumber}, this is {name}; the water leak has started again."),
            V("{greet}, {name} {g_bol} {apt} से, बाथरूम की पाइप फिर लीक कर रही है।",
              "{greet}, {name} {g_bol} {apt} se, bathroom ki pipe phir leak kar rahi hai.",
              "{greet}, this is {name} from {apt}; the bathroom pipe is leaking again."),
        ),
        L(
            V("फ़्लैट नंबर {flat} है, {apt} में, {locality}।",
              "Flat number {flat} hai, {apt} mein, {locality}.",
              "The flat number is {flat}, in {apt}, {locality}."),
            V("पता {locality} है, फ़्लैट {flat}, आप पहले भी आ चुके हैं।",
              "Pata {locality} hai, flat {flat}, aap pehle bhi aa chuke hain.",
              "The address is {locality}, flat {flat}; you have been here before."),
        ),
        L(
            V("आपने {d1} को {charge} लेकर जोड़ ठीक किया था।",
              "Aapne {d1} ko {charge} lekar jod theek kiya tha.",
              "On {d1} you took {charge} and fixed the joint."),
            V("{charge} नहीं, सॉरी, {charge} ही लिए थे आपने, {d1} को।",
              "{charge} nahin, sorry, {charge} hi liye the aapne, {d1} ko.",
              "Not {charge} — sorry, {charge} is what you took, on {d1}."),
        ),
        L(
            V("अब {d2} से फिर टपकना शुरू हो गया है, नीचे वाले परेशान हैं।",
              "Ab {d2} se phir tapakna shuru ho gaya hai, neeche waale pareshaan hain.",
              "Now since {d2} it has started dripping again, and the people below are upset."),
            V("{neighbour} जी शिकायत कर रहे हैं कि उनकी छत पर सीलन आ गई है।",
              "{neighbour} ji shikaayat kar rahe hain ki unki chhat par seelan aa gayi hai.",
              "{neighbour} is complaining that damp has come on their ceiling."),
        ),
        L(
            V("मैंने न कोई नल बदला, न {d1} के बाद कुछ खुलवाया।",
              "Maine na koi nal badla, na {d1} ke baad kuch khulvaaya.",
              "I have not changed any tap, nor had anything opened up since {d1}."),
            V("न प्रेशर ज़्यादा है, न {weeks} हफ़्ते में कोई और काम हुआ है।",
              "Na pressure zyaada hai, na {weeks} hafte mein koi aur kaam hua hai.",
              "The pressure is not high, and no other work has been done in {weeks} weeks."),
        ),
        OPT(
            V("आपने कहा था कि {weeks} हफ़्ते तो क्या, साल भर दिक़्क़त नहीं आएगी।",
              "Aapne kaha tha ki {weeks} hafte to kya, saal bhar dikkat nahin aayegi.",
              "You had said there would be no trouble for a year, let alone {weeks} weeks."),
            V("अगर {flat} की पाइप बदलनी है तो बता दीजिए, मैं सामान मँगवा {g_lunga}।",
              "Agar {flat} ki pipe badalni hai to bata dijiye, main saamaan mangva {g_lunga}.",
              "If the pipe in flat {flat} has to be replaced, tell me and I will have the material brought."),
        ),
        OPT(
            V("{neighbour} जी सोसाइटी में शिकायत करने की बात कर रहे हैं।",
              "{neighbour} ji society mein shikaayat karne ki baat kar rahe hain.",
              "{neighbour} is talking of complaining to the society."),
            V("{weeks} हफ़्ते से पानी बर्बाद हो रहा है, और बिल भी बढ़ रहा है।",
              "{weeks} hafte se paani barbaad ho raha hai, aur bill bhi badh raha hai.",
              "Water has been going to waste for {weeks} weeks, and the bill is going up as well."),
        ),
        OPT(
            V("आप {time} तक आ जाइए, मैं घर पर ही {g_rahunga}।",
              "Aap {time} tak aa jaaiye, main ghar par hi {g_rahunga}.",
              "Please come by {time}; I will be at home."),
            V("इस बार {charge} दोबारा नहीं {g_dunga}, काम गारंटी में होना चाहिए।",
              "Is baar {charge} dobaara nahin {g_dunga}, kaam guarantee mein hona chaahiye.",
              "This time I will not pay {charge} again; the work should be under guarantee."),
        ),
        L(
            V("अगर {days} दिन में नहीं आए, तो मैं दूसरे प्लंबर से करवा {g_lunga}।",
              "Agar {days} din mein nahin aaye, to main doosre plumber se karva {g_lunga}.",
              "If you do not come within {days} days, I will get it done by another plumber."),
            V("{days} दिन में आकर देख जाइए, {phone} पर पहले बता दीजिएगा।",
              "{days} din mein aakar dekh jaaiye, {phone} par pehle bata dijiyega.",
              "Please come and look within {days} days, and let me know on {phone} first."),
        ),
    ],
)


SCENARIOS = [sc_catering, sc_tent, sc_photo, sc_sweets, sc_ac, sc_plumber]


# Openers that do not begin with a greeting.
sc_catering.lines[0].variants += [
    V("{d1} की शादी के खाने का ऑर्डर पक्का करना था, {guests} मेहमान हैं।",
      "{d1} ki shaadi ke khaane ka order pakka karna tha, {guests} mehmaan hain.",
      "I wanted to confirm the catering order for the wedding on {d1}; there are {guests} guests."),
    V("{name} {g_bol} {locality} से, {caterer} से मेन्यू तय करना था।",
      "{name} {g_bol} {locality} se, {caterer} se menu tay karna tha.",
      "This is {name} from {locality}; I wanted to settle the menu with {caterer}."),
]

sc_tent.lines[0].variants += [
    V("{d1} के कार्यक्रम के लिए {quoted} में टेंट तय हुआ था।",
      "{d1} ke kaaryakram ke liye {quoted} mein tent tay hua tha.",
      "The tent for the function on {d1} was settled at {quoted}."),
    V("{name} {g_bol} {locality} से, {shop} से बुकिंग पक्की करनी थी।",
      "{name} {g_bol} {locality} se, {shop} se booking pakki karni thi.",
      "This is {name} from {locality}; I wanted to confirm the booking with {shop}."),
]

sc_photo.lines[0].variants += [
    V("{d1} की शादी की एलबम {months} महीने बाद भी नहीं मिली।",
      "{d1} ki shaadi ki album {months} mahine baad bhi nahin mili.",
      "The album from the wedding on {d1} has not come even after {months} months."),
    V("{name} {g_bol}, {shop} को {paid} दे {g_chuka} हूँ, काम अधूरा है।",
      "{name} {g_bol}, {shop} ko {paid} de {g_chuka} hoon, kaam adhoora hai.",
      "This is {name}; I have paid {shop} {paid} and the work is unfinished."),
]

sc_sweets.lines[0].variants += [
    V("{d1} के लिए {kg} किलो मिठाई का ऑर्डर देना था।",
      "{d1} ke liye {kg} kilo mithaai ka order dena tha.",
      "I wanted to place an order for {kg} kilos of sweets for {d1}."),
    V("{name} {g_bol} {locality} से, {shop} से मिठाई लेनी थी।",
      "{name} {g_bol} {locality} se, {shop} se mithaai leni thi.",
      "This is {name} from {locality}; I wanted to order sweets from {shop}."),
]

sc_ac.lines[0].variants += [
    V("{d1} को {total} लेकर एसी की सर्विस हुई, और {d2} से हालत और ख़राब है।",
      "{d1} ko {total} lekar AC ki service hui, aur {d2} se haalat aur kharaab hai.",
      "The air conditioner was serviced for {total} on {d1}, and since {d2} it is worse."),
    V("{name} {g_bol} {locality} से, {shop} से करवाई सर्विस के बाद दिक़्क़त है।",
      "{name} {g_bol} {locality} se, {shop} se karvaayi service ke baad dikkat hai.",
      "This is {name} from {locality}; there has been trouble since the service by {shop}."),
]

sc_plumber.lines[0].variants += [
    V("फ़्लैट {flat} की वही पाइप {d2} से दोबारा लीक कर रही है।",
      "Flat {flat} ki wahi pipe {d2} se dobaara leak kar rahi hai.",
      "The same pipe in flat {flat} has been leaking again since {d2}."),
    V("{name} {g_bol} {apt} से, {charge} लेकर किया काम चला ही नहीं।",
      "{name} {g_bol} {apt} se, {charge} lekar kiya kaam chala hi nahin.",
      "This is {name} from {apt}; the work done for {charge} has not lasted at all."),
]
