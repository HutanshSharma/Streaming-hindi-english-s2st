# Online orders, couriers, returns and warranty service.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, digits, num, small


# --------------------------------------------------------------------------
# A parcel going to the wrong flat
# --------------------------------------------------------------------------

def b_parcel(rng):
    name, g, _ = S.gendered(rng)
    right_flat = rng.randrange(101, 899)
    wrong_flat = right_flat + rng.choice([100, 200, -100, 198])
    price = rng.randrange(8, 90) * 100 + rng.choice([0, 99])
    return dict(
        name=name, apt=S.pick(rng, E.APARTMENT), locality=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY), item=S.pick(rng, E.APPLIANCE),
        price=num(price), right_flat=num(right_flat), wrong_flat=num(abs(wrong_flat)),
        order=S.alpha_code(rng, 2, 6, [2, 3, 3]), d1=S.a_date(rng),
        d2=S.a_date(rng), phone=S.phone(rng), alt=S.phone(rng),
        time=clock(rng.choice([5, 6, 7]), rng.choice([0, 30]), "shaam"),
        courier=S.pick(rng, E.COURIER),
        days=small(rng.choice([1, 2, 3])), **g)


sc_parcel = Scenario(
    "parcel_address", "A parcel going to the wrong flat",
    ["ecommerce", "digits", "amounts", "negation", "condition", "self-correction"],
    b_parcel,
    [
        L(
            V("{greet}, मेरा एक पार्सल {d1} को डिलीवर होना था, पर अभी तक नहीं आया।",
              "{greet}, mera ek parcel {d1} ko deliver hona tha, par abhi tak nahin aaya.",
              "{greet}, a parcel of mine was to be delivered on {d1}, but it has still not come."),
            V("{greet}, मैं {name} {g_bol} {locality} से, ऑर्डर की डिलीवरी अटकी हुई है।",
              "{greet}, main {name} {g_bol} {locality} se, order ki delivery atki hui hai.",
              "{greet}, this is {name} from {locality}; the delivery of an order is stuck."),
        ),
        L(
            V("ऑर्डर आईडी है {order}, और सामान एक {item} है।",
              "Order ID hai {order}, aur saamaan ek {item} hai.",
              "The order ID is {order}, and the item is a {item}."),
            V("{order} वाला ऑर्डर है, उसमें {item} है जिसकी क़ीमत {price} रुपये है।",
              "{order} waala order hai, usmein {item} hai jiski keemat {price} rupaye hai.",
              "It is order {order}, containing a {item} priced at {price} rupees."),
        ),
        L(
            V("ऐप में एड्रेस ग़लत दिख रहा है, फ़्लैट नंबर {wrong_flat} लिखा है।",
              "App mein address galat dikh raha hai, flat number {wrong_flat} likha hai.",
              "The address in the app is wrong; it says flat number {wrong_flat}."),
            V("फ़्लैट {wrong_flat} नहीं, मेरा फ़्लैट {right_flat} है, ये ठीक करवा दीजिए।",
              "Flat {wrong_flat} nahin, mera flat {right_flat} hai, ye theek karva dijiye.",
              "Not flat {wrong_flat} — my flat is {right_flat}; please have this corrected."),
        ),
        L(
            V("बिल्डिंग का नाम {apt} है, {locality}, {city}।",
              "Building ka naam {apt} hai, {locality}, {city}.",
              "The building is called {apt}, in {locality}, {city}."),
            V("पता {apt} है, फ़्लैट {right_flat}, और गेट पर गार्ड हमेशा रहता है।",
              "Pata {apt} hai, flat {right_flat}, aur gate par guard hamesha rehta hai.",
              "The address is {apt}, flat {right_flat}, and there is always a guard at the gate."),
        ),
        L(
            V("डिलीवरी बॉय कॉल करे तो मेरे दूसरे नंबर पर करे, {alt}।",
              "Delivery boy call kare to mere doosre number par kare, {alt}.",
              "If the delivery person calls, he should call my other number, {alt}."),
            V("मेरा नंबर {phone} है, पर दिन में {alt} पर ही बात हो पाती है।",
              "Mera number {phone} hai, par din mein {alt} par hi baat ho paati hai.",
              "My number is {phone}, but during the day I can only be reached on {alt}."),
        ),
        OPT(
            V("और प्लीज़ उससे कैश मत माँगना, {price} का पेमेंट मैं ऑनलाइन कर {g_sakta}।",
              "Aur please usse cash mat maangna, {price} ka payment main online kar {g_sakta}.",
              "And please do not ask him for cash; I can pay the {price} online."),
            V("{price} का पेमेंट हो चुका है, इसलिए कैश ऑन डिलीवरी नहीं लगाना।",
              "{price} ka payment ho chuka hai, isliye cash on delivery nahin lagaana.",
              "The payment of {price} has already been made, so do not mark it cash on delivery."),
        ),
        OPT(
            V("{courier} वाले ने {d2} को बिना फ़ोन किए ही लौटा दिया।",
              "{courier} waale ne {d2} ko bina phone kiye hi lauta diya.",
              "The man from {courier} took it back on {d2} without even calling."),
            V("ट्रैकिंग में {d2} से स्टेटस वहीं अटका हुआ है, आगे नहीं बढ़ा।",
              "Tracking mein {d2} se status wahin atka hua hai, aage nahin badha.",
              "In the tracking, the status has been stuck since {d2} and has not moved."),
        ),
        OPT(
            V("शाम को {time} के बाद घर पर कोई न कोई रहता है।",
              "Shaam ko {time} ke baad ghar par koi na koi rehta hai.",
              "After {time} in the evening there is always somebody at home."),
            V("मैंने पता बदलने की रिक्वेस्ट नहीं डाली थी, {right_flat} पहले से ही सेव है।",
              "Maine pata badalne ki request nahin daali thi, {right_flat} pehle se hi save hai.",
              "I had not put in a request to change the address; {right_flat} was already saved."),
        ),
        L(
            V("अगर {days} दिन में पार्सल नहीं आया, तो ऑर्डर कैंसल करके {price} वापस कर दीजिए।",
              "Agar {days} din mein parcel nahin aaya, to order cancel karke {price} waapas kar dijiye.",
              "If the parcel does not come within {days} days, cancel the order and refund the {price}."),
            V("{days} दिन में {item} पहुँचा दीजिए, वरना मुझे कैंसल करना पड़ेगा।",
              "{days} din mein {item} pahunchaa dijiye, warna mujhe cancel karna padega.",
              "Please deliver the {item} within {days} days, otherwise I will have to cancel."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A return that nobody comes to collect
# --------------------------------------------------------------------------

def b_return(rng):
    name, g, _ = S.gendered(rng)
    price = rng.randrange(5, 60) * 100 + rng.choice([0, 99, 49])
    d1, d2 = S.two_dates(rng, 2, 12)
    return dict(
        name=name, locality=S.pick(rng, E.LOCALITY), city=S.pick(rng, E.CITY),
        item=S.pick(rng, E.GADGET), price=num(price),
        order=S.alpha_code(rng, 2, 6, [2, 3, 3]),
        ret=S.alpha_code(rng, 2, 5, [2, 3, 2]), d1=d1, d2=d2,
        phone=S.phone(rng), bank=S.pick(rng, E.BANK),
        days=small(rng.choice([2, 3, 5, 7])),
        times=small(rng.randrange(2, 8)), **g)


sc_return = Scenario(
    "return_pickup", "A return nobody comes to collect",
    ["ecommerce", "dates", "amounts", "negation", "condition", "self-correction"],
    b_return,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, मेरा रिटर्न पिकअप नहीं हो रहा।",
              "{greet}, main {name} {g_bol}, mera return pickup nahin ho raha.",
              "{greet}, this is {name}; my return is not being picked up."),
            V("{greet}, {name} {g_bol} {locality} से, सामान वापस करना है पर कोई आ ही नहीं रहा।",
              "{greet}, {name} {g_bol} {locality} se, saamaan waapas karna hai par koi aa hi nahin raha.",
              "{greet}, this is {name} from {locality}; I want to return an item, but nobody is coming."),
        ),
        L(
            V("ऑर्डर नंबर {order} है और रिटर्न आईडी {ret}।",
              "Order number {order} hai aur return ID {ret}.",
              "The order number is {order} and the return ID is {ret}."),
            V("रिटर्न {ret} पर है, नहीं नहीं, ऑर्डर {order} पर, रिटर्न आईडी {ret} है।",
              "Return {ret} par hai, nahin nahin, order {order} par, return ID {ret} hai.",
              "The return is under {ret} — no, no, the order is {order} and the return ID is {ret}."),
        ),
        L(
            V("{item} {d1} को आया था, और उसी दिन रिटर्न डाल दिया था।",
              "{item} {d1} ko aaya tha, aur usi din return daal diya tha.",
              "The {item} came on {d1}, and I put in the return the same day."),
            V("सामान {d1} का है, {price} का {item}, जो मेरे काम का नहीं निकला।",
              "Saamaan {d1} ka hai, {price} ka {item}, jo mere kaam ka nahin nikla.",
              "The item is from {d1}, a {item} worth {price}, which turned out to be of no use to me."),
        ),
        L(
            V("पिकअप की तारीख़ {times} बार बदल चुकी है, आख़िरी बार {d2} दी गई थी।",
              "Pickup ki taareekh {times} baar badal chuki hai, aakhiri baar {d2} di gayi thi.",
              "The pickup date has been changed {times} times; the last one given was {d2}."),
            V("{d2} को भी कोई नहीं आया, और ऐप में अटेम्प्टेड दिखा दिया गया।",
              "{d2} ko bhi koi nahin aaya, aur app mein attempted dikha diya gaya.",
              "Nobody came on {d2} either, and the app showed it as attempted."),
        ),
        L(
            V("मैं घर पर ही {g_raha} हूँ, और {phone} हमेशा चालू रहता है।",
              "Main ghar par hi {g_raha} hoon, aur {phone} hamesha chaalu rehta hai.",
              "I am at home itself, and {phone} is always switched on."),
            V("न किसी ने कॉल किया, न {phone} पर कोई मैसेज आया।",
              "Na kisi ne call kiya, na {phone} par koi message aaya.",
              "Nobody called, and no message came to {phone} either."),
        ),
        OPT(
            V("डिब्बा और बिल दोनों वैसे ही रखे हैं, {item} खोला तक नहीं।",
              "Dibba aur bill dono waise hi rakhe hain, {item} khola tak nahin.",
              "The box and the bill are both lying as they were; I have not even opened the {item}."),
            V("{item} न मैंने इस्तेमाल किया, न उसका कोई टैग हटाया, {d1} से डिब्बे में ही रखा है।",
              "{item} na maine istemaal kiya, na uska koi tag hataaya, {d1} se dibbe mein hi rakha hai.",
              "I have neither used the {item} nor removed any of its tags; it has been in the box since {d1}."),
        ),
        OPT(
            V("पैसा {bank} वाले कार्ड से गया था, वहीं वापस आना चाहिए।",
              "Paisa {bank} waale card se gaya tha, wahin waapas aana chaahiye.",
              "The money went from the {bank} card, and it should come back there."),
            V("{price} का रिफ़ंड मुझे खाते में चाहिए, वाउचर नहीं।",
              "{price} ka refund mujhe khaate mein chaahiye, voucher nahin.",
              "I want the refund of {price} in my account, not as a voucher."),
        ),
        OPT(
            V("{locality} में आपके लोग रोज़ डिलीवरी देने आते हैं, पिकअप क्यों नहीं?",
              "{locality} mein aapke log roz delivery dene aate hain, pickup kyun nahin?",
              "Your people come to {locality} to deliver every day, so why not for a pickup?"),
            V("रिटर्न विंडो {d2} के बाद बंद हो जाएगी, मुझे उसी की चिंता है।",
              "Return window {d2} ke baad band ho jaayegi, mujhe usi ki chinta hai.",
              "The return window will close after {d2}, and that is what worries me."),
        ),
        L(
            V("अगर {days} दिन में पिकअप नहीं हुआ, तो मैं शिकायत दर्ज {g_karunga}।",
              "Agar {days} din mein pickup nahin hua, to main shikaayat darj {g_karunga}.",
              "If the pickup does not happen within {days} days, I will register a complaint."),
            V("{days} दिन में आदमी भेजिए और {phone} पर टाइम बता दीजिए।",
              "{days} din mein aadmi bhejiye aur {phone} par time bata dijiye.",
              "Please send someone within {days} days and tell me the time on {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# An appliance that arrived damaged
# --------------------------------------------------------------------------

def b_damaged(rng):
    name, g, _ = S.gendered(rng)
    price = rng.randrange(20, 350) * 100
    d1, d2 = S.two_dates(rng, 1, 6)
    return dict(
        name=name, item=S.pick(rng, E.APPLIANCE), shop=S.pick(rng, E.SHOP),
        locality=S.pick(rng, E.LOCALITY), city=S.pick(rng, E.CITY),
        price=num(price), order=S.alpha_code(rng, 2, 6, [2, 3, 3]),
        d1=d1, d2=d2, phone=S.phone(rng),
        courier=S.pick(rng, E.COURIER),
        days=small(rng.choice([2, 3, 5])),
        boy=S.person(rng, "m"),
        months=small(rng.choice([6, 12, 18, 24])), **g)


sc_damaged = Scenario(
    "damaged_item", "An appliance that arrived damaged",
    ["ecommerce", "amounts", "negation", "condition", "self-correction"],
    b_damaged,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {locality} से, जो सामान आया है वो टूटा हुआ है।",
              "{greet}, main {name} {g_bol} {locality} se, jo saamaan aaya hai wo toota hua hai.",
              "{greet}, this is {name} from {locality}; the item that has come is broken."),
            V("{greet}, {name} {g_bol}, {d1} को आया {item} ख़राब निकला है।",
              "{greet}, {name} {g_bol}, {d1} ko aaya {item} kharaab nikla hai.",
              "{greet}, this is {name}; the {item} that came on {d1} has turned out to be faulty."),
        ),
        L(
            V("ऑर्डर नंबर {order} है, और {item} की क़ीमत {price} है।",
              "Order number {order} hai, aur {item} ki keemat {price} hai.",
              "The order number is {order}, and the {item} costs {price}."),
            V("{price} का {item} था, ऑर्डर {order} पर, {d1} को डिलीवर हुआ।",
              "{price} ka {item} tha, order {order} par, {d1} ko deliver hua.",
              "It was a {item} worth {price}, on order {order}, delivered on {d1}."),
        ),
        L(
            V("{d1} को डिब्बा खोलते ही दिखा कि {item} एक तरफ़ से दबा हुआ है और ढक्कन टूटा है।",
              "{d1} ko dibba kholte hi dikha ki {item} ek taraf se daba hua hai aur dhakkan toota hai.",
              "The moment I opened the box on {d1}, I saw the {item} was dented on one side and the lid was broken."),
            V("{item} चालू ही नहीं हो रहा, और प्लास्टिक में दरार भी है।",
              "{item} chaalu hi nahin ho raha, aur plastic mein daraar bhi hai.",
              "The {item} does not even switch on, and there is a crack in the plastic as well."),
        ),
        L(
            V("{boy} ने डिब्बा खोलकर दिखाने ही नहीं दिया, जल्दी में निकल गया।",
              "{boy} ne dibba kholkar dikhaane hi nahin diya, jaldi mein nikal gaya.",
              "{boy} did not even let me open the box in front of him; he left in a hurry."),
            V("न मैंने {item} गिराया, न खोलने में कोई ज़ोर लगाया, डिब्बा {boy} के सामने ही रखा था।",
              "Na maine {item} giraaya, na kholne mein koi zor lagaaya, dibba {boy} ke saamne hi rakha tha.",
              "I neither dropped the {item} nor forced it open; the box was lying right in front of {boy}."),
        ),
        L(
            V("मैंने {d2} को ऐप में शिकायत डाल दी थी, फ़ोटो भी लगाए थे।",
              "Maine {d2} ko app mein shikaayat daal di thi, photo bhi lagaaye the.",
              "I put a complaint in the app on {d2} and attached photographs as well."),
            V("{d2} की शिकायत पर जवाब आया कि रिप्लेसमेंट नहीं होगा, ये ठीक नहीं है।",
              "{d2} ki shikaayat par jawaab aaya ki replacement nahin hoga, ye theek nahin hai.",
              "On my complaint of {d2} the reply came that there will be no replacement, which is not right."),
        ),
        OPT(
            V("सामान पर {months} महीने की वारंटी भी लिखी है, वो अलग बात है।",
              "Saamaan par {months} mahine ki warranty bhi likhi hai, wo alag baat hai.",
              "The item also carries a {months}-month warranty, which is a separate matter."),
            V("{shop} से लेता तो वहीं बदल जाता, ऑनलाइन में यही दिक़्क़त है।",
              "{shop} se leta to wahin badal jaata, online mein yahi dikkat hai.",
              "Had I bought it from {shop} it would have been exchanged there; this is the problem with buying online."),
        ),
        OPT(
            V("{courier} की पैकिंग भी बहुत हल्की थी, अंदर कुछ नहीं भरा था।",
              "{courier} ki packing bhi bahut halki thi, andar kuch nahin bhara tha.",
              "The packing from {courier} was also very flimsy; nothing was stuffed inside."),
            V("मुझे रिप्लेसमेंट चाहिए, और नहीं हो सकता तो पूरा {price} वापस।",
              "Mujhe replacement chaahiye, aur nahin ho sakta to poora {price} waapas.",
              "I want a replacement, and if that is not possible then the full {price} back."),
        ),
        OPT(
            V("{item} घर के रोज़ के काम का है, इसलिए जल्दी चाहिए।",
              "{item} ghar ke roz ke kaam ka hai, isliye jaldi chaahiye.",
              "The {item} is for everyday use at home, so I need it quickly."),
            V("बिल और डिब्बा दोनों {d1} वाले ही रखे हैं, कुछ फेंका नहीं है।",
              "Bill aur dibba dono {d1} waale hi rakhe hain, kuch phenka nahin hai.",
              "I have kept both the bill and the box from {d1}; I have thrown nothing away."),
        ),
        L(
            V("अगर {days} दिन में फ़ैसला नहीं हुआ, तो मैं उपभोक्ता फ़ोरम में {g_jaunga}।",
              "Agar {days} din mein faisla nahin hua, to main upbhokta forum mein {g_jaunga}.",
              "If no decision is made within {days} days, I will go to the consumer forum."),
            V("{days} दिन में जवाब दीजिए और {phone} पर कॉल कर लीजिए।",
              "{days} din mein jawaab dijiye aur {phone} par call kar lijiye.",
              "Please reply within {days} days and call me on {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A size exchange that went wrong
# --------------------------------------------------------------------------

def b_exchange(rng):
    name, g, _ = S.gendered(rng)
    price = rng.randrange(4, 30) * 100 + rng.choice([0, 99])
    d1, d2 = S.two_dates(rng, 2, 10)
    return dict(
        name=name, locality=S.pick(rng, E.LOCALITY), city=S.pick(rng, E.CITY),
        price=num(price), order=S.alpha_code(rng, 2, 6, [2, 3, 3]),
        d1=d1, d2=d2, phone=S.phone(rng),
        size1=small(rng.choice([38, 40, 42, 44])),
        size2=small(rng.choice([30, 32, 34, 36])),
        bank=S.pick(rng, E.BANK), days=small(rng.choice([2, 3, 5])),
        gift=S.pick(rng, E.RELATION_F), **g)


sc_exchange = Scenario(
    "size_exchange", "A clothing exchange sent in the wrong size again",
    ["ecommerce", "numbers", "negation", "condition", "self-correction"],
    b_exchange,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, एक्सचेंज में फिर से ग़लत साइज़ आ गया है।",
              "{greet}, main {name} {g_bol}, exchange mein phir se galat size aa gaya hai.",
              "{greet}, this is {name}; the wrong size has come again in the exchange."),
            V("{greet}, {name} {g_bol} {locality} से, कपड़ों के ऑर्डर में गड़बड़ है।",
              "{greet}, {name} {g_bol} {locality} se, kapdon ke order mein gadbad hai.",
              "{greet}, this is {name} from {locality}; there is a problem with a clothing order."),
        ),
        L(
            V("ऑर्डर नंबर {order} है, {d1} को डिलीवर हुआ था।",
              "Order number {order} hai, {d1} ko deliver hua tha.",
              "The order number is {order}; it was delivered on {d1}."),
            V("{d1} वाला ऑर्डर {order} है, और क़ीमत {price} थी।",
              "{d1} waala order {order} hai, aur keemat {price} thi.",
              "The order from {d1} is {order}, and the price was {price}."),
        ),
        L(
            V("मैंने {order} में साइज़ {size1} माँगा था, और आया {size2}।",
              "Maine {order} mein size {size1} maanga tha, aur aaya {size2}.",
              "In order {order} I had asked for size {size1}, and size {size2} has come."),
            V("साइज़ {size2} नहीं, सॉरी, {size1} चाहिए था, {order} में भी यही लिखा था।",
              "Size {size2} nahin, sorry, {size1} chaahiye tha, {order} mein bhi yahi likha tha.",
              "Not size {size2} — sorry, I needed {size1}, and order {order} said the same."),
        ),
        L(
            V("एक्सचेंज {d2} को किया था, और तब भी {size1} ही चुना था।",
              "Exchange {d2} ko kiya tha, aur tab bhi {size1} hi chuna tha.",
              "I made the exchange on {d2}, and even then I chose {size1}."),
            V("{d2} की रिक्वेस्ट में साफ़ {size1} लिखा था, फिर ये कैसे हुआ?",
              "{d2} ki request mein saaf {size1} likha tha, phir ye kaise hua?",
              "The request on {d2} clearly said {size1}, so how did this happen?"),
        ),
        L(
            V("कपड़ा {gift} के लिए {d1} को लिया था, और उनका नाप {size1} ही है।",
              "Kapda {gift} ke liye {d1} ko liya tha, aur unka naap {size1} hi hai.",
              "I bought the clothes for my {gift} on {d1}, and her size is {size1}."),
            V("न मैंने साइज़ बदला, न {order} में {size1} के अलावा कोई और नाप डाला।",
              "Na maine size badla, na {order} mein {size1} ke alaawa koi aur naap daala.",
              "I did not change the size, nor did I put any measurement other than {size1} on order {order}."),
        ),
        OPT(
            V("अब मुझे एक्सचेंज नहीं, सीधे {price} का रिफ़ंड चाहिए।",
              "Ab mujhe exchange nahin, seedhe {price} ka refund chaahiye.",
              "Now I do not want an exchange; I want a straight refund of {price}."),
            V("पैसा {bank} वाले खाते में ही आना चाहिए, वहीं से गया था।",
              "Paisa {bank} waale khaate mein hi aana chaahiye, wahin se gaya tha.",
              "The money should come back into the {bank} account; that is where it went from."),
        ),
        OPT(
            V("दो बार में {d1} और {d2}, दोनों बार ग़लत सामान आया है।",
              "Do baar mein {d1} aur {d2}, dono baar galat saamaan aaya hai.",
              "On both occasions, {d1} and {d2}, the wrong item has come."),
            V("{d1} वाले टैग और बिल दोनों अब भी लगे हुए हैं, कुछ पहना नहीं गया।",
              "{d1} waale tag aur bill dono ab bhi lage hue hain, kuch pehna nahin gaya.",
              "Both the tag and the bill from {d1} are still attached; nothing has been worn."),
        ),
        OPT(
            V("शादी {d2} के बाद ही है, इसलिए अब देर का कोई फ़ायदा नहीं।",
              "Shaadi {d2} ke baad hi hai, isliye ab der ka koi faayda nahin.",
              "The wedding is just after {d2}, so there is no point in any more delay."),
            V("{locality} में आपका पिकअप आसानी से आ जाता है, वो करवा दीजिए।",
              "{locality} mein aapka pickup aasaani se aa jaata hai, wo karva dijiye.",
              "Your pickup comes easily to {locality}; please arrange that."),
        ),
        L(
            V("अगर {days} दिन में रिफ़ंड नहीं हुआ, तो मैं रिव्यू और शिकायत दोनों {g_karunga}।",
              "Agar {days} din mein refund nahin hua, to main review aur shikaayat dono {g_karunga}.",
              "If the refund does not come within {days} days, I will post a review and file a complaint."),
            V("{days} दिन में पिकअप करवाकर {phone} पर कन्फ़र्मेशन भेज दीजिए।",
              "{days} din mein pickup karvaakar {phone} par confirmation bhej dijiye.",
              "Please arrange the pickup within {days} days and send the confirmation to {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A courier consignment that has gone missing
# --------------------------------------------------------------------------

def b_courier(rng):
    name, g, _ = S.gendered(rng)
    value = rng.randrange(20, 200) * 100
    charge = rng.randrange(1, 9) * 100
    d1, d2 = S.two_dates(rng, 3, 15)
    return dict(
        name=name, courier=S.pick(rng, E.COURIER), frm=S.pick(rng, E.CITY),
        to=S.pick(rng, E.CITY), value=num(value), charge=num(charge),
        docket=S.numeric_code(rng, 11, [3, 4, 4]), d1=d1, d2=d2,
        phone=S.phone(rng), receiver=S.person(rng),
        shop=S.pick(rng, E.SHOP), days=small(rng.choice([3, 5, 7])),
        kg=small(rng.choice([2, 3, 5, 8])), **g)


sc_courier = Scenario(
    "courier_lost", "A courier consignment that has gone missing",
    ["ecommerce", "digits", "amounts", "negation", "condition", "self-correction"],
    b_courier,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, {courier} से भेजा हुआ पार्सल नहीं पहुँचा।",
              "{greet}, main {name} {g_bol}, {courier} se bheja hua parcel nahin pahuncha.",
              "{greet}, this is {name}; a parcel sent through {courier} has not arrived."),
            V("{greet}, {name} {g_bol} {frm} से, कूरियर गुम हो गया लगता है।",
              "{greet}, {name} {g_bol} {frm} se, courier gum ho gaya lagta hai.",
              "{greet}, this is {name} from {frm}; it seems the courier has been lost."),
        ),
        L(
            V("डॉकेट नंबर {docket} है, {frm} से {to} भेजा था।",
              "Docket number {docket} hai, {frm} se {to} bheja tha.",
              "The docket number is {docket}; it was sent from {frm} to {to}."),
            V("कंसाइनमेंट नंबर {docket} है, वज़न {kg} किलो था।",
              "Consignment number {docket} hai, wazan {kg} kilo tha.",
              "The consignment number is {docket}, and the weight was {kg} kilos."),
        ),
        L(
            V("{d1} को बुक करवाया था और {charge} चार्ज भी दिया था।",
              "{d1} ko book karvaaya tha aur {charge} charge bhi diya tha.",
              "I booked it on {d1} and paid a charge of {charge} as well."),
            V("बुकिंग {d1} की है, नहीं नहीं, {d1} को ही बुक हुआ था, रसीद मेरे पास है।",
              "Booking {d1} ki hai, nahin nahin, {d1} ko hi book hua tha, raseed mere paas hai.",
              "The booking is from {d1} — no, no, it was booked on {d1} itself, and I have the receipt."),
        ),
        L(
            V("पहुँचना {d2} को था, और {receiver} को अभी तक कुछ नहीं मिला।",
              "Pahunchna {d2} ko tha, aur {receiver} ko abhi tak kuch nahin mila.",
              "It was to arrive on {d2}, and {receiver} has received nothing so far."),
            V("{receiver} रोज़ पूछ रहे हैं, और ट्रैकिंग {d2} से आगे नहीं बढ़ी।",
              "{receiver} roz pooch rahe hain, aur tracking {d2} se aage nahin badhi.",
              "{receiver} asks every day, and the tracking has not moved past {d2}."),
        ),
        L(
            V("अंदर {shop} से लिया सामान था, क़ीमत क़रीब {value}।",
              "Andar {shop} se liya saamaan tha, keemat kareeb {value}.",
              "Inside were goods bought from {shop}, worth about {value}."),
            V("न सामान टूटने वाला था, न कोई मना की हुई चीज़, सिर्फ़ {value} का माल था।",
              "Na saamaan tootne waala tha, na koi mana ki hui cheez, sirf {value} ka maal tha.",
              "The goods were neither breakable nor a prohibited item; it was simply goods worth {value}."),
        ),
        OPT(
            V("आपके ऑफ़िस में {d2} को पूछा था, वहाँ भी कोई जवाब नहीं मिला।",
              "Aapke office mein {d2} ko poocha tha, wahaan bhi koi jawaab nahin mila.",
              "I asked at your office on {d2}, and got no answer there either."),
            V("{courier} की वेबसाइट पर स्टेटस आउट फ़ॉर डिलीवरी ही दिख रहा है।",
              "{courier} ki website par status out for delivery hi dikh raha hai.",
              "On the {courier} website the status still shows as out for delivery."),
        ),
        OPT(
            V("पता पूरा लिखा था, और {receiver} का नंबर भी साथ दिया था।",
              "Pata poora likha tha, aur {receiver} ka number bhi saath diya tha.",
              "The address was written in full, and I had given the number of {receiver} too."),
            V("{to} में पता ढूँढ़ने में कोई दिक़्क़त नहीं है, पहले भी सामान गया है वहाँ।",
              "{to} mein pata dhoondhne mein koi dikkat nahin hai, pehle bhi saamaan gaya hai wahaan.",
              "There is no difficulty finding the address in {to}; goods have gone there before as well."),
        ),
        OPT(
            V("अगर {docket} वाला सामान गुम हुआ है तो साफ़ बता दीजिए, मैं क्लेम लगा {g_dunga}।",
              "Agar {docket} waala saamaan gum hua hai to saaf bata dijiye, main claim laga {g_dunga}.",
              "If the goods under {docket} are lost, please say so clearly and I will put in a claim."),
            V("{charge} तो मैंने दे ही दिया था, उस पर तो कोई सवाल नहीं।",
              "{charge} to maine de hi diya tha, us par to koi sawaal nahin.",
              "I had already paid the {charge}; there is no question about that."),
        ),
        L(
            V("अगर {days} दिन में पार्सल नहीं मिला, तो मैं {value} का क्लेम {g_karunga}।",
              "Agar {days} din mein parcel nahin mila, to main {value} ka claim {g_karunga}.",
              "If the parcel is not found within {days} days, I will claim {value}."),
            V("{days} दिन में पता लगाकर {phone} पर बता दीजिए, {docket} के साथ।",
              "{days} din mein pata lagaakar {phone} par bata dijiye, {docket} ke saath.",
              "Please find out within {days} days and tell me on {phone}, quoting {docket}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A warranty repair that keeps being put off
# --------------------------------------------------------------------------

def b_warranty(rng):
    name, g, _ = S.gendered(rng)
    price = rng.randrange(60, 450) * 100
    months_old = rng.randrange(2, 20)
    warranty = rng.choice([12, 24, 36])
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, item=S.pick(rng, E.APPLIANCE), shop=S.pick(rng, E.SHOP),
        city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        price=num(price), old=small(months_old), warranty=small(warranty),
        d1=d1, d2=d2, phone=S.phone(rng),
        cno=S.alpha_code(rng, 2, 6, [2, 3, 3]),
        tech=S.person(rng, "m"), days=small(rng.choice([3, 5, 7])),
        visits=small(rng.randrange(2, 8)), **g)


sc_warranty = Scenario(
    "warranty_service", "A warranty repair that keeps being put off",
    ["ecommerce", "amounts", "dates", "negation", "condition", "self-correction"],
    b_warranty,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {locality} से, वारंटी में सर्विस नहीं मिल रही।",
              "{greet}, main {name} {g_bol} {locality} se, warranty mein service nahin mil rahi.",
              "{greet}, this is {name} from {locality}; I am not getting service under warranty."),
            V("{greet}, {name} {g_bol}, मेरा {item} ख़राब है और कोई ठीक करने नहीं आ रहा।",
              "{greet}, {name} {g_bol}, mera {item} kharaab hai aur koi theek karne nahin aa raha.",
              "{greet}, this is {name}; my {item} is faulty and nobody is coming to fix it."),
        ),
        L(
            V("{item} मैंने {shop} से {price} में लिया था, {old} महीने पहले।",
              "{item} maine {shop} se {price} mein liya tha, {old} mahine pehle.",
              "I bought the {item} from {shop} for {price}, {old} months ago."),
            V("क़ीमत {price} थी और वारंटी {warranty} महीने की है, बिल मेरे पास है।",
              "Keemat {price} thi aur warranty {warranty} mahine ki hai, bill mere paas hai.",
              "The price was {price} and the warranty is {warranty} months; I have the bill."),
        ),
        L(
            V("{d1} को शिकायत दर्ज करवाई थी, नंबर {cno} मिला था।",
              "{d1} ko shikaayat darj karvaayi thi, number {cno} mila tha.",
              "I registered a complaint on {d1} and got number {cno}."),
            V("कंप्लेंट {cno} है, जो {d1} से खुली पड़ी है।",
              "Complaint {cno} hai, jo {d1} se khuli padi hai.",
              "The complaint is {cno}, and it has been open since {d1}."),
        ),
        L(
            V("टेक्नीशियन {tech} {visits} बार आए, पर हर बार पार्ट नहीं लाए।",
              "Technician {tech} {visits} baar aaye, par har baar part nahin laaye.",
              "The technician, {tech}, came {visits} times, but each time without the part."),
            V("{visits} विज़िट हो चुकी हैं, और {item} अभी भी वैसा ही पड़ा है।",
              "{visits} visit ho chuki hain, aur {item} abhi bhi waisa hi pada hai.",
              "{visits} visits have been made, and the {item} is still lying just as it was."),
        ),
        L(
            V("वारंटी {warranty} महीने की है और {price} वाली मशीन को अभी {old} महीने ही हुए हैं।",
              "Warranty {warranty} mahine ki hai aur {price} waali machine ko abhi {old} mahine hi hue hain.",
              "The warranty is for {warranty} months, and the machine costing {price} is only {old} months old."),
            V("मशीन {old} महीने पुरानी है, सॉरी, {old} महीने ही चली है, और बिल {price} का है।",
              "Machine {old} mahine purani hai, sorry, {old} mahine hi chali hai, aur bill {price} ka hai.",
              "The machine is {old} months old — sorry, it has run only {old} months — and the bill is {price}."),
        ),
        OPT(
            V("{tech} जी अब पैसे माँग रहे हैं, जबकि वारंटी {d2} तक चालू है।",
              "{tech} ji ab paise maang rahe hain, jabki warranty {d2} tak chaalu hai.",
              "{tech} is now asking for money, although the warranty runs until {d2}."),
            V("न मैंने {item} बाहर से ठीक करवाया, न सील तोड़ी, {d1} से वैसा ही पड़ा है।",
              "Na maine {item} baahar se theek karvaaya, na seal todi, {d1} se waisa hi pada hai.",
              "I have not had the {item} repaired outside nor broken the seal; it has lain untouched since {d1}."),
        ),
        OPT(
            V("{shop} वाले कहते हैं कि कंपनी देखेगी, और कंपनी {shop} पर डाल रही है।",
              "{shop} waale kehte hain ki company dekhegi, aur company {shop} par daal rahi hai.",
              "{shop} says the company will handle it, and the company puts it on {shop}."),
            V("बिल और वारंटी कार्ड दोनों {phone} पर भेज {g_sakta}।",
              "Bill aur warranty card dono {phone} par bhej {g_sakta}.",
              "I can send both the bill and the warranty card from {phone}."),
        ),
        OPT(
            V("{item} के बिना घर का काम रुका हुआ है, {d1} से यही हाल है।",
              "{item} ke bina ghar ka kaam ruka hua hai, {d1} se yahi haal hai.",
              "Without the {item} the housework is held up; it has been like this since {d1}."),
            V("या तो ठीक कीजिए, या {price} का रिप्लेसमेंट दीजिए।",
              "Ya to theek kijiye, ya {price} ka replacement dijiye.",
              "Either repair it, or give a replacement worth {price}."),
        ),
        L(
            V("अगर {days} दिन में ठीक नहीं हुआ, तो मैं कंज़्यूमर कोर्ट {g_jaunga}।",
              "Agar {days} din mein theek nahin hua, to main consumer court {g_jaunga}.",
              "If it is not repaired within {days} days, I will go to the consumer court."),
            V("{days} दिन में आदमी भेजिए और {phone} पर टाइम बता दीजिए।",
              "{days} din mein aadmi bhejiye aur {phone} par time bata dijiye.",
              "Please send someone within {days} days and tell me the time on {phone}."),
        ),
    ],
)


SCENARIOS = [sc_parcel, sc_return, sc_damaged, sc_exchange, sc_courier,
             sc_warranty]


# Openers that do not begin with a greeting.
sc_parcel.lines[0].variants += [
    V("ऑर्डर {order} का पार्सल {d1} को आना था, और पता ही ग़लत चढ़ा है।",
      "Order {order} ka parcel {d1} ko aana tha, aur pata hi galat chadha hai.",
      "The parcel for order {order} was due on {d1}, and the address on it is wrong."),
    V("{name} {g_bol} {locality} से, {price} का सामान अब तक नहीं पहुँचा।",
      "{name} {g_bol} {locality} se, {price} ka saamaan ab tak nahin pahuncha.",
      "This is {name} from {locality}; goods worth {price} have still not arrived."),
]

sc_return.lines[0].variants += [
    V("रिटर्न {ret} पर {times} बार तारीख़ मिल चुकी है, और कोई आया नहीं।",
      "Return {ret} par {times} baar taareekh mil chuki hai, aur koi aaya nahin.",
      "I have been given a date {times} times on return {ret}, and nobody has come."),
    V("{name} {g_bol}, {d1} को आया {item} वापस करना है।",
      "{name} {g_bol}, {d1} ko aaya {item} waapas karna hai.",
      "This is {name}; I want to return the {item} that came on {d1}."),
]

sc_damaged.lines[0].variants += [
    V("ऑर्डर {order} में आया {item} डिब्बे के अंदर ही टूटा निकला।",
      "Order {order} mein aaya {item} dibbe ke andar hi toota nikla.",
      "The {item} that came in order {order} was broken inside the box itself."),
    V("{name} {g_bol}, {price} का सामान ख़राब हालत में मिला है।",
      "{name} {g_bol}, {price} ka saamaan kharaab haalat mein mila hai.",
      "This is {name}; goods worth {price} have arrived in a damaged condition."),
]

sc_exchange.lines[0].variants += [
    V("ऑर्डर {order} में एक्सचेंज के बाद भी साइज़ {size2} ही आया है।",
      "Order {order} mein exchange ke baad bhi size {size2} hi aaya hai.",
      "Even after the exchange, order {order} has come in size {size2} again."),
    V("{name} {g_bol}, {d1} वाले कपड़ों का नाप दोबारा ग़लत निकला।",
      "{name} {g_bol}, {d1} waale kapdon ka naap dobaara galat nikla.",
      "This is {name}; the size of the clothes from {d1} has come out wrong a second time."),
]

sc_courier.lines[0].variants += [
    V("डॉकेट {docket} का पार्सल {to} में अब तक नहीं पहुँचा।",
      "Docket {docket} ka parcel {to} mein ab tak nahin pahuncha.",
      "The parcel on docket {docket} has still not reached {to}."),
    V("{name} {g_bol} {frm} से, {value} का सामान रास्ते में ही गुम हो गया।",
      "{name} {g_bol} {frm} se, {value} ka saamaan raaste mein hi gum ho gaya.",
      "This is {name} from {frm}; goods worth {value} have gone missing on the way."),
]

sc_warranty.lines[0].variants += [
    V("{d1} से शिकायत {cno} खुली पड़ी है, और {item} अब तक ठीक नहीं हुआ।",
      "{d1} se shikaayat {cno} khuli padi hai, aur {item} ab tak theek nahin hua.",
      "Since {d1} complaint {cno} has stayed open, and the {item} has still not been repaired."),
    V("{name} {g_bol}, {price} का {item} वारंटी में होते हुए भी बंद पड़ा है।",
      "{name} {g_bol}, {price} ka {item} warranty mein hote hue bhi band pada hai.",
      "This is {name}; a {item} worth {price} is lying dead even though it is under warranty."),
]
