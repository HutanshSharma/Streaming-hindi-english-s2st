# Pets: boarding, vaccination cards, grooming, adoption.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, rupees, small


def b_boarding(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 20)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        rate=rupees(rng.choice([400, 550, 700])),
        total=rupees(rng.choice([3500, 4900, 6300])),
        ref=S.numeric_code(rng, 6, [6], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([9, 10]), rng.choice([0, 30]), "subah"),
        nights=small(rng.choice([5, 7, 9])),
        days=small(rng.choice([2, 3, 4])), **g)


sc_boarding = Scenario(
    "pet_boarding", "Leaving a dog at a boarding kennel during a trip",
    ["amounts", "numbers", "times", "digits", "negation", "condition"],
    b_boarding,
    [
        L(
            V("{greet}, {name} {g_bol}, कुत्ते को रखवाने के बारे में पूछना है।",
              "{greet}, {name} {g_bol}, kutte ko rakhvaane ke baare mein poochhna hai.",
              "{greet}, this is {name}; I want to ask about boarding my dog."),
            V("{greet}, मैं {name} {g_bol} {locality} से बोल {g_raha} हूँ।",
              "{greet}, main {name} {g_bol} {locality} se bol {g_raha} hoon.",
              "{greet}, this is {name} speaking from {locality}."),
            V("{d1} से {nights} रात के लिए जगह चाहिए।",
              "{d1} se {nights} raat ke liye jagah chaahiye.",
              "I need a place from {d1} for {nights} nights."),
            V("{name} {g_bol}, {city} से बाहर जाना है, कुत्ता अकेला रह जाएगा।",
              "{name} {g_bol}, {city} se baahar jaana hai, kutta akela reh jaayega.",
              "This is {name}; I have to travel out of {city} and the dog will be alone."),
        ),
        L(
            V("पिछली बार संदर्भ {ref} पर रखवाया था।",
              "Pichhli baar sandarbh {ref} par rakhvaaya tha.",
              "Last time I boarded him under reference {ref}."),
            V("उम्र पाँच साल है और टीके सब लगे हुए हैं।",
              "Umar paanch saal hai aur teeke sab lage hue hain.",
              "He is five years old and all his shots are done."),
        ),
        L(
            V("एक रात का {rate} बताया गया था।",
              "Ek raat ka {rate} bataaya gaya tha.",
              "{rate} a night was quoted to me."),
            V("{nights} रात का कुल {total} बनता है, यही सही है?",
              "{nights} raat ka kul {total} banta hai, yahi sahi hai?",
              "For {nights} nights that comes to {total} in all; is that right?"),
        ),
        OPT(
            V("खाना मैं अपना भेज {g_dunga}, वही खाने की आदत है।",
              "Khaana main apna bhej {g_dunga}, wahi khaane ki aadat hai.",
              "I will send his own food; that is what he is used to."),
            V("दवा भी एक है, सुबह {time} पर देनी होती है।",
              "Dawa bhi ek hai, subah {time} par deni hoti hai.",
              "There is one medicine too, to be given at {time} in the morning."),
        ),
        L(
            V("न वह काटता है, न भौंकता रहता है।",
              "Na wah kaatta hai, na bhaunkta rehta hai.",
              "He neither bites nor keeps barking."),
            V("पर दूसरे कुत्तों के साथ पिंजरे में नहीं रखना।",
              "Par doosre kutton ke saath pinjre mein nahin rakhna.",
              "But do not keep him in a cage with other dogs."),
        ),
        OPT(
            V("पिछली बार लौटते समय वह बहुत दुबला हो गया था।",
              "Pichhli baar lautte samay wah bahut dubla ho gaya tha.",
              "Last time when I got back he had become very thin."),
            V("इस बार खाने का ध्यान रखा जाए।",
              "Is baar khaane ka dhyaan rakha jaaye.",
              "This time his food should be looked after."),
        ),
        OPT(
            V("रोज़ एक तस्वीर {phone} पर भेज {g_sakta} हैं?",
              "Roz ek tasveer {phone} par bhej {g_sakta} hain?",
              "Can you send one photo a day to {phone}?"),
            V("इससे घर वालों को तसल्ली रहेगी।",
              "Isse ghar waalon ko tasalli rahegi.",
              "That will put the family at ease."),
        ),
        OPT(
            V("{d2} को सुबह {time} पर लेने आ {g_jaunga}।",
              "{d2} ko subah {time} par lene aa {g_jaunga}.",
              "I will come to collect him at {time} on the morning of {d2}."),
            V("उससे पहले नहीं आ {g_paunga}।",
              "Usse pehle nahin aa {g_paunga}.",
              "I will not be able to come before that."),
        ),
        L(
            V("अगर {days} दिन में जगह पक्की नहीं हुई, तो मुझे कहीं और देखना पड़ेगा।",
              "Agar {days} din mein jagah pakki nahin hui, to mujhe kahin aur dekhna padega.",
              "If the place is not confirmed within {days} days, I will have to look elsewhere."),
            V("अगर {total} में ही बात बने, तो मैं आज अग्रिम भेज {g_dunga}।",
              "Agar {total} mein hi baat bane, to main aaj agrim bhej {g_dunga}.",
              "If it settles at {total}, I will send the advance today."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {d1} को जगह है या नहीं।",
              "Kripya {phone} par bata dijiye ki {d1} ko jagah hai ya nahin.",
              "Please tell me on {phone} whether there is space on {d1}."),
            V("तय हो जाए तो {phone} पर पर्ची भेज दीजिए।",
              "Tay ho jaaye to {phone} par parchi bhej dijiye.",
              "Once fixed, send the slip to {phone}."),
        ),
    ])


def b_petcard(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, city=S.pick(rng, E.CITY), hospital=S.pick(rng, E.HOSPITAL),
        fee=rupees(rng.choice([450, 600, 900])),
        card=S.alpha_code(rng, 2, 5, style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        months=small(rng.choice([8, 11, 14])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_petcard = Scenario(
    "pet_vaccine_card", "A vaccination card not updated after a shot",
    ["organisations", "dates", "amounts", "digits", "negation", "condition"],
    b_petcard,
    [
        L(
            V("{greet}, {name} {g_bol}, टीके का कार्ड नहीं भरा गया।",
              "{greet}, {name} {g_bol}, teeke ka card nahin bhara gaya.",
              "{greet}, this is {name}; the vaccination card was not filled in."),
            V("{greet}, मैं {name} {g_bol} {city} से, कार्ड {card} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, card {card} mera hai.",
              "{greet}, this is {name} from {city}; card {card} is mine."),
            V("{d1} को {hospital} में टीका लगवाया था।",
              "{d1} ko {hospital} mein teeka lagvaaya tha.",
              "On {d1} I got the shot given at {hospital}."),
            V("{name} {g_bol}, {fee} भी दिए, पर कार्ड पर मोहर नहीं लगी।",
              "{name} {g_bol}, {fee} bhi diye, par card par mohar nahin lagi.",
              "This is {name}; I even paid {fee}, but the card was not stamped."),
        ),
        L(
            V("कार्ड संख्या {card} है और {hospital} से बना था।",
              "Card sankhya {card} hai aur {hospital} se bana tha.",
              "The card number is {card} and it was made at {hospital}."),
            V("कुत्ते की उम्र {months} महीने है।",
              "Kutte ki umar {months} maheene hai.",
              "The dog is {months} months old."),
        ),
        L(
            V("रसीद मेरे पास है, उस पर {fee} लिखा है।",
              "Raseed mere paas hai, us par {fee} likha hai.",
              "I have the receipt, and {fee} is written on it."),
            V("पर कार्ड पर तारीख़ और डॉक्टर के हस्ताक्षर नहीं हैं।",
              "Par card par taareekh aur doctor ke hastaakshar nahin hain.",
              "But the card has neither the date nor the doctor signature."),
        ),
        OPT(
            V("{d2} को बाहर जाना है, वहाँ कार्ड माँगा जाएगा।",
              "{d2} ko baahar jaana hai, wahaan card maanga jaayega.",
              "I have to travel on {d2}, and the card will be asked for there."),
            V("बिना मोहर के कोई नहीं मानेगा।",
              "Bina mohar ke koi nahin maanega.",
              "Without the stamp nobody will accept it."),
        ),
        L(
            V("न मैंने कार्ड खोया, न किसी और को दिया।",
              "Na maine card khoya, na kisi aur ko diya.",
              "I neither lost the card nor gave it to anyone."),
            V("{card} वैसा ही पड़ा है, ख़ाली।",
              "{card} waisa hi pada hai, khaali.",
              "{card} is lying just as it was, blank."),
        ),
        OPT(
            V("अगले टीके की तारीख़ भी लिख देनी चाहिए थी।",
              "Agle teeke ki taareekh bhi likh deni chaahiye thi.",
              "The date of the next shot should also have been written."),
            V("वह भी अब बता दीजिए।",
              "Wah bhi ab bata dijiye.",
              "Do tell me that now as well."),
        ),
        OPT(
            V("{hospital} में दो बार फ़ोन किया था।",
              "{hospital} mein do baar phone kiya tha.",
              "I had rung {hospital} twice."),
            V("हर बार डॉक्टर मौजूद नहीं था।",
              "Har baar doctor maujood nahin tha.",
              "Each time the doctor was not present."),
        ),
        OPT(
            V("अगर कार्ड दोबारा बनाना पड़े, तो मैं बनवा {g_lunga}।",
              "Agar card dobaara banaana pade, to main banvaa {g_lunga}.",
              "If the card has to be remade, I will get it remade."),
            V("बस रिकॉर्ड में तारीख़ ठीक दर्ज हो जाए।",
              "Bas record mein taareekh theek darj ho jaaye.",
              "Only let the date be recorded correctly."),
        ),
        L(
            V("अगर {days} दिन में मोहर नहीं लगी, तो {d2} का जाना टल जाएगा।",
              "Agar {days} din mein mohar nahin lagi, to {d2} ka jaana tal jaayega.",
              "If the stamp is not put within {days} days, the trip on {d2} will be put off."),
            V("अगर {card} पर तारीख़ चढ़ जाए, तो मेरा काम हो जाएगा।",
              "Agar {card} par taareekh chadh jaaye, to mera kaam ho jaayega.",
              "If the date gets entered on {card}, my work is done."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि डॉक्टर कब मिलेंगे।",
              "Kripya {phone} par bata dijiye ki doctor kab milenge.",
              "Please tell me on {phone} when the doctor will be available."),
            V("समय तय हो जाए तो {phone} पर ख़बर कर दीजिए।",
              "Samay tay ho jaaye to {phone} par khabar kar dijiye.",
              "Once a time is fixed, let me know on {phone}."),
        ),
    ])


def b_grooming(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 14)
    return dict(
        name=name, city=S.pick(rng, E.CITY), shop=S.pick(rng, E.SHOP),
        quote=rupees(rng.choice([800, 1200, 1500])),
        billed=rupees(rng.choice([1800, 2400, 2900])),
        ref=S.numeric_code(rng, 5, [5], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([4, 5]), rng.choice([0, 30]), "shaam"),
        days=small(rng.choice([2, 3, 5])), **g)


sc_grooming = Scenario(
    "pet_grooming", "A grooming visit billed far above the quote",
    ["amounts", "times", "organisations", "digits", "negation", "self-correction"],
    b_grooming,
    [
        L(
            V("{greet}, {name} {g_bol}, नहलाने का बिल बहुत ज़्यादा बना।",
              "{greet}, {name} {g_bol}, nahlaane ka bill bahut zyaada bana.",
              "{greet}, this is {name}; the grooming bill came out far too high."),
            V("{greet}, मैं {name} {g_bol} {city} से, पर्ची {ref} मेरी है।",
              "{greet}, main {name} {g_bol} {city} se, parchi {ref} meri hai.",
              "{greet}, this is {name} from {city}; slip {ref} is mine."),
            V("{d1} को {time} पर {shop} में कुत्ते को ले गया था।",
              "{d1} ko {time} par {shop} mein kutte ko le gaya tha.",
              "On {d1} at {time} I took the dog to {shop}."),
            V("{name} {g_bol}, {quote} कहा गया था, {billed} ले लिए।",
              "{name} {g_bol}, {quote} kaha gaya tha, {billed} le liye.",
              "This is {name}; {quote} was quoted and {billed} was charged."),
        ),
        L(
            V("पर्ची संख्या {ref} है और {shop} की है।",
              "Parchi sankhya {ref} hai aur {shop} ki hai.",
              "The slip number is {ref} and it is from {shop}."),
            V("फ़ोन पर {quote} ही बताया गया था।",
              "Phone par {quote} hi bataaya gaya tha.",
              "On the phone only {quote} was quoted."),
        ),
        L(
            V("नहलाना और नाख़ून काटना, इतना ही कहा था।",
              "Nahlaana aur naakhun kaatna, itna hi kaha tha.",
              "A bath and nail clipping, that is all I had asked for."),
            V("{billed} में क्या-क्या जोड़ा है, यह बताइए।",
              "{billed} mein kya-kya joda hai, yah bataaiye.",
              "Tell me what all has been added into {billed}."),
        ),
        OPT(
            V("बिना पूछे बाल भी छोटे कर दिए थे।",
              "Bina poochhe baal bhi chhote kar diye the.",
              "Without asking, they had also cut the hair short."),
            V("नहीं, सॉरी, बाल तो मैंने कहे थे, पर रंग नहीं।",
              "Nahin, sorry, baal to maine kahe the, par rang nahin.",
              "No, sorry, I had asked for the hair, but not the colouring."),
        ),
        L(
            V("न मैंने कोई और सेवा माँगी, न किसी काग़ज़ पर दस्तख़त किए।",
              "Na maine koi aur seva maangi, na kisi kaagaz par dastakhat kiye.",
              "I asked for no other service and signed no paper."),
            V("{ref} पर मेरे हस्ताक्षर नहीं हैं।",
              "{ref} par mere hastaakshar nahin hain.",
              "There is no signature of mine on {ref}."),
        ),
        OPT(
            V("कुत्ते के कान में ज़ख़्म भी हो गया था।",
              "Kutte ke kaan mein zakhm bhi ho gaya tha.",
              "There was also a cut on the dog ear."),
            V("उसकी दवा का ख़र्च अलग लगा।",
              "Uski dawa ka kharch alag laga.",
              "The medicine for that cost extra."),
        ),
        OPT(
            V("{shop} में पहले भी तीन बार जा {g_chuka} हूँ।",
              "{shop} mein pehle bhi teen baar ja {g_chuka} hoon.",
              "I have been to {shop} three times before as well."),
            V("कभी इतना बिल नहीं बना था।",
              "Kabhi itna bill nahin bana tha.",
              "Never before had the bill come to this much."),
        ),
        OPT(
            V("अगर अतिरिक्त काम हुआ है, तो काग़ज़ पर दिखा दीजिए।",
              "Agar atirikt kaam hua hai, to kaagaz par dikha dijiye.",
              "If extra work was done, show it on paper."),
            V("दिख जाए तो मैं पैसा दे {g_dunga}।",
              "Dikh jaaye to main paisa de {g_dunga}.",
              "If it is shown, I will pay the money."),
        ),
        L(
            V("अगर {days} दिन में अंतर नहीं लौटा, तो मैं लिखकर शिकायत कर {g_dunga}।",
              "Agar {days} din mein antar nahin lauta, to main likhkar shikaayat kar {g_dunga}.",
              "If the difference is not returned within {days} days, I will complain in writing."),
            V("अगर {quote} के हिसाब से बिल बन जाए, तो मामला ख़त्म।",
              "Agar {quote} ke hisaab se bill ban jaaye, to maamla khatm.",
              "If the bill is redone at {quote}, the matter ends."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki {ref} par kya tay hua.",
              "Please tell me on {phone} what was decided on {ref}."),
            V("{d2} तक {phone} पर जवाब दे दीजिए।",
              "{d2} tak {phone} par jawaab de dijiye.",
              "Give me an answer on {phone} by {d2}."),
        ),
    ])


def b_adopt(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 20)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        relation=S.pick(rng, E.RELATION_M),
        fee=rupees(rng.choice([500, 1000, 1500])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([10, 11]), rng.choice([0, 30]), "subah"),
        months=small(rng.choice([3, 4, 6])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_adopt = Scenario(
    "pet_adoption", "Asking a shelter about adopting a puppy",
    ["numbers", "times", "amounts", "digits", "negation", "condition"],
    b_adopt,
    [
        L(
            V("{greet}, {name} {g_bol}, पिल्ला गोद लेने के बारे में पूछना है।",
              "{greet}, {name} {g_bol}, pilla god lene ke baare mein poochhna hai.",
              "{greet}, this is {name}; I want to ask about adopting a puppy."),
            V("{greet}, मैं {name} {g_bol} {locality} से बोल {g_raha} हूँ।",
              "{greet}, main {name} {g_bol} {locality} se bol {g_raha} hoon.",
              "{greet}, this is {name} speaking from {locality}."),
            V("आपके यहाँ {months} महीने के पिल्ले हैं, ऐसा सुना था।",
              "Aapke yahaan {months} maheene ke pille hain, aisa suna tha.",
              "I had heard you have puppies of about {months} months."),
            V("{name} {g_bol}, {city} में {g_rehta} हूँ, घर में जगह है।",
              "{name} {g_bol}, {city} mein {g_rehta} hoon, ghar mein jagah hai.",
              "This is {name}; I live in {city} and there is room at home."),
        ),
        L(
            V("वेबसाइट पर संदर्भ {ref} दिया था, उसी के बारे में पूछ {g_raha} हूँ।",
              "Website par sandarbh {ref} diya tha, usi ke baare mein poochh {g_raha} hoon.",
              "Reference {ref} was given on the website; I am asking about that one."),
            V("घर {locality} में है, नीचे आँगन भी है।",
              "Ghar {locality} mein hai, neeche aangan bhi hai.",
              "The house is in {locality} and there is a yard below."),
        ),
        L(
            V("गोद लेने का शुल्क {fee} बताया गया था।",
              "God lene ka shulk {fee} bataaya gaya tha.",
              "The adoption fee was stated as {fee}."),
            V("उसमें टीके और नसबंदी जुड़ी है या अलग?",
              "Usmein teeke aur nasbandi judi hai ya alag?",
              "Does that include the shots and sterilisation, or are they separate?"),
        ),
        OPT(
            V("घर में मेरे {relation} भी रहते हैं, सब राज़ी हैं।",
              "Ghar mein mere {relation} bhi rehte hain, sab raazi hain.",
              "My {relation} also lives at home, and everyone agrees."),
            V("दिन में कोई न कोई घर पर रहता ही है।",
              "Din mein koi na koi ghar par rehta hi hai.",
              "Somebody is always at home during the day."),
        ),
        L(
            V("न मैंने पहले कभी पिल्ला पाला, न किसी को लौटाया।",
              "Na maine pehle kabhi pilla paala, na kisi ko lautaaya.",
              "I have never kept a puppy before, and never returned one."),
            V("इसलिए सब कुछ पूछ लेना {g_chahta}।",
              "Isliye sab kuch poochh lena {g_chahta}.",
              "That is why I want to ask about everything."),
        ),
        OPT(
            V("खाने का ख़र्च महीने का कितना बैठेगा?",
              "Khaane ka kharch maheene ka kitna baithega?",
              "How much will the food cost come to a month?"),
            V("यह भी बता दीजिए तो हिसाब लगा {g_lunga}।",
              "Yah bhi bata dijiye to hisaab laga {g_lunga}.",
              "Tell me that too and I will work it out."),
        ),
        OPT(
            V("{d1} को {time} पर देखने आ {g_sakta}।",
              "{d1} ko {time} par dekhne aa {g_sakta}.",
              "I can come and see at {time} on {d1}."),
            V("दफ़्तर उस दिन खुला रहेगा या नहीं?",
              "Daftar us din khula rahega ya nahin?",
              "Will the office be open that day or not?"),
        ),
        OPT(
            V("घर देखने आना हो, तो आ जाइए।",
              "Ghar dekhne aana ho, to aa jaaiye.",
              "If you want to come and see the house, do come."),
            V("{phone} पर समय बता दीजिए।",
              "{phone} par samay bata dijiye.",
              "Tell me a time on {phone}."),
        ),
        L(
            V("अगर {days} दिन में जवाब नहीं आया, तो मैं किसी और जगह पूछ {g_lunga}।",
              "Agar {days} din mein jawaab nahin aaya, to main kisi aur jagah poochh {g_lunga}.",
              "If no answer comes within {days} days, I will ask somewhere else."),
            V("अगर {ref} वाला पिल्ला मिल जाए, तो मैं {d2} को ले आ {g_jaunga}।",
              "Agar {ref} waala pilla mil jaaye, to main {d2} ko le aa {g_jaunga}.",
              "If the puppy under {ref} is available, I will bring him home on {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि आगे क्या करना है।",
              "Kripya {phone} par bata dijiye ki aage kya karna hai.",
              "Please tell me on {phone} what to do next."),
            V("काग़ज़ की सूची {phone} पर भेज दीजिए।",
              "Kaagaz ki soochi {phone} par bhej dijiye.",
              "Send the list of papers to {phone}."),
        ),
    ])


SCENARIOS = [sc_boarding, sc_petcard, sc_grooming, sc_adopt]
