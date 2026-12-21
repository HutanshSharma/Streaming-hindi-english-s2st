# Farming, second set: seed quality, veterinary, poultry, pumps, market rates.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_seed(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 15, 70)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), village=S.pick(rng, E.VILLAGE),
        city=S.pick(rng, E.CITY), crop=S.pick(rng, E.CROP),
        cost=rupees(rng.choice([4800, 7200, 11000, 16000])),
        loss=rupees(rng.choice([28000, 45000, 70000])),
        bags=small(rng.choice([4, 6, 9, 12])),
        acres=small(rng.choice([2, 3, 5, 8])),
        bill=S.numeric_code(rng, 7, [3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([7, 10, 15])), **g)


sc_seed = Scenario(
    "seed_quality", "Seed that did not germinate across a whole field",
    ["amounts", "numbers", "places", "digits", "negation", "condition"],
    b_seed,
    [
        L(
            V("{greet}, {name} {g_bol} {village} से, बीज को लेकर शिकायत है।",
              "{greet}, {name} {g_bol} {village} se, beej ko lekar shikaayat hai.",
              "{greet}, this is {name} from {village}; I have a complaint about seed."),
            V("{greet}, मैं {name} {g_bol}, {d1} को आपके यहाँ से बीज लिया था।",
              "{greet}, main {name} {g_bol}, {d1} ko aapke yahaan se beej liya tha.",
              "{greet}, this is {name}; I bought seed from you on {d1}."),
            V("बिल संख्या {bill} है, {bags} बोरे {crop} का बीज लिया था।",
              "Bill sankhya {bill} hai, {bags} bore {crop} ka beej liya tha.",
              "The bill number is {bill}; I took {bags} sacks of {crop} seed."),
            V("{name} {g_bol}, पूरे {acres} बीघे में अंकुर ही नहीं निकले।",
              "{name} {g_bol}, poore {acres} beeghe mein ankur hi nahin nikle.",
              "This is {name}; across all {acres} bighas nothing sprouted at all."),
        ),
        L(
            V("बिल {bill} पर {bags} बोरे लिखे हैं और {cost} लिए गए थे।",
              "Bill {bill} par {bags} bore likhe hain aur {cost} liye gaye the.",
              "Bill {bill} shows {bags} sacks and {cost} was charged."),
            V("{crop} का बीज {d1} को लिया था, बुवाई उसी हफ़्ते हुई थी।",
              "{crop} ka beej {d1} ko liya tha, buvaai usi hafte hui thi.",
              "The {crop} seed was bought on {d1}, and sowing was done that same week."),
        ),
        L(
            V("{acres} बीघे में मुश्किल से चौथाई अंकुर निकले हैं।",
              "{acres} beeghe mein mushkil se chauthaai ankur nikle hain.",
              "In {acres} bighas barely a quarter has sprouted."),
            V("क़रीब {loss} का नुक़सान बैठ चुका है, यह मेरा अंदाज़ा है।",
              "Kareeb {loss} ka nuksaan baith chuka hai, yah mera andaaza hai.",
              "A loss of about {loss} has already been suffered, by my estimate."),
        ),
        OPT(
            V("खेत में पानी समय पर दिया था, कोई कमी नहीं रखी।",
              "Khet mein paani samay par diya tha, koi kami nahin rakhi.",
              "I watered the field on time and was not careless in anything."),
            V("{d2} तक दोबारा बुवाई का मौसम निकल जाएगा।",
              "{d2} tak dobaara buvaai ka mausam nikal jaayega.",
              "By {d2} the season for re-sowing will have gone."),
        ),
        L(
            V("न खाद ग़लत डाली, न बीज को कहीं नमी लगी।",
              "Na khaad galat daali, na beej ko kahin nami lagi.",
              "I did not use the wrong fertiliser, and the seed got no moisture anywhere."),
            V("{bill} वाले बोरे सीलबंद ही खोले थे, यह मेरे पड़ोसी भी जानते हैं।",
              "{bill} waale bore seelband hi khole the, yah mere padosi bhi jaante hain.",
              "The sacks from {bill} were opened sealed, as my neighbours also know."),
        ),
        OPT(
            V("{village} के तीन और किसानों के साथ यही हुआ है।",
              "{village} ke teen aur kisaanon ke saath yahi hua hai.",
              "The same thing has happened to three other farmers in {village}."),
            V("सबने एक ही बोरे के बीज से बुवाई की थी।",
              "Sabne ek hi bore ke beej se buvaai ki thi.",
              "All of them sowed from the same lot of seed."),
        ),
        OPT(
            V("कृषि विभाग से जाँच करवा लीजिए, हम तैयार हैं।",
              "Krishi vibhaag se jaanch karva lijiye, hum taiyaar hain.",
              "Have it inspected by the agriculture department; we are willing."),
            V("खाली बोरे और {bill} दोनों संभालकर रखे हैं।",
              "Khaali bore aur {bill} donon sambhaalkar rakhe hain.",
              "I have kept both the empty sacks and {bill} safely."),
        ),
        OPT(
            V("{cost} वापस नहीं चाहिए, पर {loss} की कुछ भरपाई होनी चाहिए।",
              "{cost} waapas nahin chaahiye, par {loss} ki kuch bharpaai honi chaahiye.",
              "I do not want {cost} back, but something should be made good against {loss}."),
            V("अगर दूसरा बीज दे दीजिए, तो मैं {d2} से पहले बो {g_dunga}।",
              "Agar doosra beej de dijiye, to main {d2} se pehle bo {g_dunga}.",
              "If you give me other seed, I will sow before {d2}."),
        ),
        L(
            V("अगर {days} दिन में कोई जवाब नहीं मिला, तो हम सब मिलकर शिकायत करेंगे।",
              "Agar {days} din mein koi jawaab nahin mila, to hum sab milkar shikaayat karenge.",
              "If no answer comes within {days} days, we will all complain together."),
            V("अगर {bill} पर जाँच हो जाए, तो सच सामने आ जाएगा।",
              "Agar {bill} par jaanch ho jaaye, to sach saamne aa jaayega.",
              "If an inquiry is held on {bill}, the truth will come out."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {bill} पर क्या किया जाएगा।",
              "Kripya {phone} par bata dijiye ki {bill} par kya kiya jaayega.",
              "Please tell me on {phone} what will be done about {bill}."),
            V("{city} से कोई आए तो {phone} पर पहले ख़बर कर दीजिए।",
              "{city} se koi aaye to {phone} par pehle khabar kar dijiye.",
              "If somebody comes from {city}, let me know on {phone} first."),
        ),
    ])


def b_vet(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 12)
    return dict(
        name=name, village=S.pick(rng, E.VILLAGE), city=S.pick(rng, E.CITY),
        medicine=S.pick(rng, E.MEDICINE),
        fee=rupees(rng.choice([300, 500, 800, 1200])),
        value=rupees(rng.choice([35000, 50000, 72000])),
        cattle=small(rng.choice([2, 3, 5, 8])),
        litres=small(rng.choice([6, 9, 12, 16])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([7, 8, 9]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([2, 3, 5])), **g)


sc_vet = Scenario(
    "veterinary_visit", "Calling a vet out to a sick buffalo",
    ["places", "times", "numbers", "amounts", "negation", "condition"],
    b_vet,
    [
        L(
            V("{greet}, {name} {g_bol} {village} से, भैंस बीमार हो गई है।",
              "{greet}, {name} {g_bol} {village} se, bhains beemaar ho gayi hai.",
              "{greet}, this is {name} from {village}; the buffalo has fallen ill."),
            V("{greet}, मैं {name} {g_bol}, डॉक्टर साहब को भिजवाना है।",
              "{greet}, main {name} {g_bol}, doctor saahab ko bhijvaana hai.",
              "{greet}, this is {name}; I need the doctor sent out."),
            V("{d1} से चारा नहीं खा रही, दूध भी बंद हो गया है।",
              "{d1} se chaara nahin kha rahi, doodh bhi band ho gaya hai.",
              "Since {d1} she has not eaten fodder, and the milk has stopped too."),
            V("{name} {g_bol}, घर में {cattle} जानवर हैं, एक की हालत ख़राब है।",
              "{name} {g_bol}, ghar mein {cattle} jaanwar hain, ek ki haalat kharaab hai.",
              "This is {name}; there are {cattle} animals at home and one is in a bad way."),
        ),
        L(
            V("{d1} से हालत बिगड़ रही है, कुछ खा नहीं रही।",
              "{d1} se haalat bigad rahi hai, kuch kha nahin rahi.",
              "Her condition has been worsening since {d1}; she is eating nothing."),
            V("रोज़ {litres} लीटर दूध देती थी, अब कुछ भी नहीं।",
              "Roz {litres} litre doodh deti thi, ab kuch bhi nahin.",
              "She used to give {litres} litres of milk a day, and now nothing at all."),
        ),
        L(
            V("{village} तक आने का {fee} लगता है, यह मुझे मंज़ूर है।",
              "{village} tak aane ka {fee} lagta hai, yah mujhe manzoor hai.",
              "{fee} is charged for coming out to {village}, and I accept that."),
            V("{time} तक कोई आ जाए तो सबसे अच्छा रहेगा।",
              "{time} tak koi aa jaaye to sabse achchha rahega.",
              "It would be best if somebody could come by {time}."),
        ),
        OPT(
            V("पिछली बार {medicine} दी गई थी, उससे आराम हो गया था।",
              "Pichhli baar {medicine} di gayi thi, usse aaraam ho gaya tha.",
              "Last time {medicine} was given and it brought relief."),
            V("अगर वही दवा चाहिए तो मैं {city} से मँगवा {g_lunga}।",
              "Agar wahi dawa chaahiye to main {city} se mangva {g_lunga}.",
              "If the same medicine is needed, I will have it brought from {city}."),
        ),
        L(
            V("न कोई चोट लगी है, न कुछ ग़लत खाया है।",
              "Na koi chot lagi hai, na kuch galat khaaya hai.",
              "She has no injury, and has eaten nothing wrong."),
            V("बाक़ी {cattle} जानवर बिलकुल ठीक हैं, सिर्फ़ यही है।",
              "Baaki {cattle} jaanwar bilkul theek hain, sirf yahi hai.",
              "The other {cattle} animals are perfectly fine; it is only this one."),
        ),
        OPT(
            V("{value} की भैंस है, घर की सारी कमाई इसी से है।",
              "{value} ki bhains hai, ghar ki saari kamaai isi se hai.",
              "She is a buffalo worth {value}, and the whole household's earning comes from her."),
            V("अगर कुछ हो गया तो बहुत नुक़सान हो जाएगा।",
              "Agar kuch ho gaya to bahut nuksaan ho jaayega.",
              "If anything happens to her, the loss will be very great."),
        ),
        OPT(
            V("गाँव में कोई और डॉक्टर नहीं है, {city} दूर पड़ता है।",
              "Gaanv mein koi aur doctor nahin hai, {city} door padta hai.",
              "There is no other doctor in the village, and {city} is far."),
            V("जानवर को ले जाना भी इस हालत में मुश्किल है।",
              "Jaanwar ko le jaana bhi is haalat mein mushkil hai.",
              "Taking the animal anywhere in this condition is difficult too."),
        ),
        OPT(
            V("रास्ता पक्का है, गाड़ी सीधे घर तक आ {g_sakta} है।",
              "Raasta pakka hai, gaadi seedhe ghar tak aa {g_sakta} hai.",
              "The road is metalled; a vehicle can come right up to the house."),
            V("{ref} पर पहले भी एक बार बुलवा {g_chuka} हूँ।",
              "{ref} par pehle bhi ek baar bulva {g_chuka} hoon.",
              "I have had someone called out once before on {ref}."),
        ),
        L(
            V("अगर {days} दिन और ऐसे ही रहा, तो बचाना मुश्किल हो जाएगा।",
              "Agar {days} din aur aise hi raha, to bachaana mushkil ho jaayega.",
              "If it goes on like this for {days} more days, saving her will be difficult."),
            V("अगर {time} तक कोई आ जाए, तो शायद संभल जाए।",
              "Agar {time} tak koi aa jaaye, to shaayad sambhal jaaye.",
              "If somebody comes by {time}, she may yet pull through."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि डॉक्टर कब तक आएँगे।",
              "Kripya {phone} par bata dijiye ki doctor kab tak aayenge.",
              "Please tell me on {phone} by when the doctor will come."),
            V("चलते समय {phone} पर एक कॉल कर दीजिए।",
              "Chalte samay {phone} par ek call kar dijiye.",
              "Give me a call on {phone} when setting out."),
        ),
    ])


def b_poultry(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), village=S.pick(rng, E.VILLAGE),
        city=S.pick(rng, E.CITY),
        birds=small(rng.choice([400, 600, 900, 1200])),
        rate=rupees(rng.choice([92, 105, 118, 130])),
        total=rupees(rng.choice([48000, 72000, 96000])),
        short=rupees(rng.choice([6000, 9000, 14000])),
        ref=S.alpha_code(rng, 2, 6, [2, 3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 8)),
        days=small(rng.choice([5, 7, 10])), **g)


sc_poultry = Scenario(
    "poultry_payment", "A poultry consignment paid below the agreed rate",
    ["amounts", "numbers", "organisations", "digits", "negation", "self-correction"],
    b_poultry,
    [
        L(
            V("{greet}, {name} {g_bol} {village} से, मुर्गियों के भुगतान की बात है।",
              "{greet}, {name} {g_bol} {village} se, murgiyon ke bhugtaan ki baat hai.",
              "{greet}, this is {name} from {village}; this is about payment for poultry."),
            V("{greet}, मैं {name} {g_bol}, {d1} को {birds} मुर्गियाँ दी थीं।",
              "{greet}, main {name} {g_bol}, {d1} ko {birds} murgiyaan di theen.",
              "{greet}, this is {name}; I supplied {birds} birds on {d1}."),
            V("पर्ची {ref} है, उसी पर भाव {rate} लिखा था।",
              "Parchi {ref} hai, usi par bhaav {rate} likha tha.",
              "The slip is {ref}, and the rate written on it was {rate}."),
            V("{name} {g_bol}, {total} बनने थे, पर {short} कम मिले।",
              "{name} {g_bol}, {total} banne the, par {short} kam mile.",
              "This is {name}; {total} was due, and I got {short} less."),
        ),
        L(
            V("पर्ची संख्या {ref} है और {birds} मुर्गियाँ दर्ज हैं।",
              "Parchi sankhya {ref} hai aur {birds} murgiyaan darj hain.",
              "The slip number is {ref} and {birds} birds are recorded."),
            V("भाव {rate} प्रति किलो तय हुआ था, काग़ज़ पर भी यही है।",
              "Bhaav {rate} prati kilo tay hua tha, kaagaz par bhi yahi hai.",
              "The rate settled was {rate} a kilo, and that is what the paper says too."),
        ),
        L(
            V("हिसाब से {total} बनते हैं, पर {short} काट लिए गए।",
              "Hisaab se {total} bante hain, par {short} kaat liye gaye.",
              "By the reckoning it comes to {total}, and {short} was deducted."),
            V("{short} काटे थे, नहीं, सॉरी, उससे भी कुछ ज़्यादा कम आया।",
              "{short} kaate the, nahin, sorry, usse bhi kuch zyaada kam aaya.",
              "{short} was cut — no, sorry, somewhat more than that came up short."),
        ),
        OPT(
            V("{weeks} हफ़्ते से दाना-पानी का ख़र्च मैंने ही उठाया है।",
              "{weeks} hafte se daana-paani ka kharch maine hi uthaaya hai.",
              "For {weeks} weeks I have borne the cost of feed myself."),
            V("{d2} को अगली खेप देनी है, उससे पहले हिसाब साफ़ हो।",
              "{d2} ko agli khep deni hai, usse pehle hisaab saaf ho.",
              "The next batch is due on {d2}; let the accounting be clear before that."),
        ),
        L(
            V("न कोई मुर्गी बीमार थी, न किसी का वज़न कम निकला।",
              "Na koi murgi beemaar thi, na kisi ka wazan kam nikla.",
              "No bird was sick, and none came up short in weight."),
            V("तोल आपके आदमी के सामने ही हुआ था।",
              "Tol aapke aadmi ke saamne hi hua tha.",
              "The weighing was done in front of your own man."),
        ),
        OPT(
            V("{company} का आदमी कहता है कि ऊपर से दर बदल गई।",
              "{company} ka aadmi kehta hai ki oopar se dar badal gayi.",
              "The man from {company} says the rate was changed from above."),
            V("पर पर्ची पर तो {rate} ही लिखा हुआ है।",
              "Par parchi par to {rate} hi likha hua hai.",
              "But the slip clearly says {rate}."),
        ),
        OPT(
            V("{village} के और लोगों का भी यही हिसाब काटा गया है।",
              "{village} ke aur logon ka bhi yahi hisaab kaata gaya hai.",
              "The same deduction has been made for others in {village} too."),
            V("सबने मिलकर {city} जाने का सोचा है।",
              "Sabne milkar {city} jaane ka socha hai.",
              "We have all thought of going to {city} together."),
        ),
        OPT(
            V("अगर दर सच में बदली है, तो काग़ज़ पर दिखा दीजिए।",
              "Agar dar sach mein badli hai, to kaagaz par dikha dijiye.",
              "If the rate really changed, show it to me on paper."),
            V("दिख जाए तो मैं {short} की बात छोड़ {g_dunga}।",
              "Dikh jaaye to main {short} ki baat chhod {g_dunga}.",
              "If it is shown, I will drop the matter of {short}."),
        ),
        L(
            V("अगर {days} दिन में बाक़ी पैसा नहीं मिला, तो अगली खेप नहीं दे {g_dunga}।",
              "Agar {days} din mein baaki paisa nahin mila, to agli khep nahin de {g_dunga}.",
              "If the rest of the money does not come within {days} days, I will not supply the next batch."),
            V("अगर {rate} पर हिसाब बन जाए, तो कोई झगड़ा नहीं रहेगा।",
              "Agar {rate} par hisaab ban jaaye, to koi jhagda nahin rahega.",
              "If the account is made at {rate}, there will be no quarrel."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki {ref} par kya tay hua.",
              "Please tell me on {phone} what has been decided on {ref}."),
            V("पैसा भेजते ही {phone} पर ख़बर कर दीजिए।",
              "Paisa bhejte hi {phone} par khabar kar dijiye.",
              "As soon as the money is sent, let me know on {phone}."),
        ),
    ])


def b_pump(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 50)
    return dict(
        name=name, village=S.pick(rng, E.VILLAGE), city=S.pick(rng, E.CITY),
        crop=S.pick(rng, E.CROP),
        fee=rupees(rng.choice([6000, 9500, 15000, 24000])),
        hp=small(rng.choice([3, 5, 7, 10])),
        acres=small(rng.choice([3, 5, 8, 12])),
        app=S.numeric_code(rng, 9, [3, 3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(3, 16)),
        days=small(rng.choice([10, 15, 21])), **g)


sc_pump = Scenario(
    "pump_connection", "An electricity connection for a tube well, still pending",
    ["places", "amounts", "numbers", "digits", "negation", "condition"],
    b_pump,
    [
        L(
            V("{greet}, {name} {g_bol} {village} से, नलकूप का कनेक्शन चाहिए।",
              "{greet}, {name} {g_bol} {village} se, nalkoop ka connection chaahiye.",
              "{greet}, this is {name} from {village}; I need a tube well connection."),
            V("{greet}, मैं {name} {g_bol}, आवेदन {app} के बारे में पूछना है।",
              "{greet}, main {name} {g_bol}, aavedan {app} ke baare mein poochhna hai.",
              "{greet}, this is {name}; I want to ask about application {app}."),
            V("{d1} को {fee} जमा किए थे, {months} महीने हो गए।",
              "{d1} ko {fee} jama kiye the, {months} mahine ho gaye.",
              "I paid {fee} on {d1}, and {months} months have passed."),
            V("{name} {g_bol}, {hp} हॉर्स पावर की मोटर लगवानी है।",
              "{name} {g_bol}, {hp} horse power ki motor lagvaani hai.",
              "This is {name}; I need a {hp} horsepower motor fitted."),
        ),
        L(
            V("आवेदन संख्या {app} है और {fee} पूरे जमा हो चुके हैं।",
              "Aavedan sankhya {app} hai aur {fee} poore jama ho chuke hain.",
              "The application number is {app} and the full {fee} has been paid."),
            V("{hp} हॉर्स पावर का भार माँगा था, यही काग़ज़ पर है।",
              "{hp} horse power ka bhaar maanga tha, yahi kaagaz par hai.",
              "I applied for a {hp} horsepower load, and that is what the paper says."),
        ),
        L(
            V("{acres} बीघे में {crop} लगी है, पानी के बिना सूख रही है।",
              "{acres} beeghe mein {crop} lagi hai, paani ke bina sookh rahi hai.",
              "{crop} is standing in {acres} bighas and drying up without water."),
            V("डीज़ल से चलाना अब महँगा पड़ रहा है।",
              "Diesel se chalaana ab mehnga pad raha hai.",
              "Running it on diesel has now become expensive."),
        ),
        OPT(
            V("खंभे {d1} से पहले ही गाड़ दिए गए थे, तार नहीं खिंचा।",
              "Khambhe {d1} se pehle hi gaad diye gaye the, taar nahin khincha.",
              "The poles were put up before {d1}, but the wire was never drawn."),
            V("ट्रांसफ़ॉर्मर भी खेत के पास ही रखा हुआ है।",
              "Transformer bhi khet ke paas hi rakha hua hai.",
              "The transformer too is lying right next to the field."),
        ),
        L(
            V("{app} में न कोई काग़ज़ कम है, न कोई बक़ाया है।",
              "{app} mein na koi kaagaz kam hai, na koi bakaaya hai.",
              "On {app} no paper is missing, and nothing is outstanding."),
            V("मैंने कहीं से सीधा तार नहीं जोड़ा, यह जाँच लीजिए।",
              "Maine kahin se seedha taar nahin joda, yah jaanch lijiye.",
              "I have not drawn a direct wire from anywhere; please check that."),
        ),
        OPT(
            V("{village} के बाक़ी खेतों में कनेक्शन पहले से लगे हैं।",
              "{village} ke baaki kheton mein connection pehle se lage hain.",
              "The other fields in {village} already have connections."),
            V("सिर्फ़ मेरा ही आवेदन अटका हुआ है, कारण पता नहीं।",
              "Sirf mera hi aavedan atka hua hai, kaaran pata nahin.",
              "Only my application is stuck, and I do not know why."),
        ),
        OPT(
            V("{city} के दफ़्तर में दो बार जा {g_chuka} हूँ।",
              "{city} ke daftar mein do baar ja {g_chuka} hoon.",
              "I have been to the office in {city} twice."),
            V("हर बार कहा जाता है कि सामग्री नहीं आई।",
              "Har baar kaha jaata hai ki saamagri nahin aayi.",
              "Every time I am told the material has not arrived."),
        ),
        OPT(
            V("अगर कुछ और जमा करना है, तो {phone} पर बता दीजिए।",
              "Agar kuch aur jama karna hai, to {phone} par bata dijiye.",
              "If anything more has to be deposited, tell me on {phone}."),
            V("मज़दूर मैं अपने लगा {g_dunga}, तार बस खिंच जाए।",
              "Mazdoor main apne laga {g_dunga}, taar bas khinch jaaye.",
              "I will put my own labourers on it; the wire just needs drawing."),
        ),
        L(
            V("अगर {days} दिन में कनेक्शन नहीं मिला, तो फ़सल हाथ से निकल जाएगी।",
              "Agar {days} din mein connection nahin mila, to fasal haath se nikal jaayegi.",
              "If the connection does not come within {days} days, the crop will be lost."),
            V("अगर {d2} तक तार खिंच जाए, तो {acres} बीघा बच जाएगा।",
              "Agar {d2} tak taar khinch jaaye, to {acres} beegha bach jaayega.",
              "If the wire is drawn by {d2}, {acres} bighas will be saved."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} पर कब काम होगा।",
              "Kripya {phone} par bata dijiye ki {app} par kab kaam hoga.",
              "Please tell me on {phone} when work on {app} will happen."),
            V("आदमी भेजने से पहले {phone} पर ख़बर कर दीजिए।",
              "Aadmi bhejne se pehle {phone} par khabar kar dijiye.",
              "Before sending men, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_seed, sc_vet, sc_poultry, sc_pump]
