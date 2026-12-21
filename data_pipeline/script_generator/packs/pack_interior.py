# Interiors: curtains, modular kitchen, false ceiling, floor tiles.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, rupees, small


def b_curtain(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 20)
    return dict(
        name=name, city=S.pick(rng, E.CITY), shop=S.pick(rng, E.SHOP),
        locality=S.pick(rng, E.LOCALITY),
        quote=rupees(rng.choice([9000, 14000, 21000])),
        advance=rupees(rng.choice([3000, 5000, 7000])),
        ref=S.numeric_code(rng, 6, [6], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        windows=small(rng.choice([5, 6, 8])),
        time=clock(rng.choice([10, 11]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([3, 5, 7])), **g)


sc_curtain = Scenario(
    "curtain_order", "Curtains stitched to the wrong length",
    ["amounts", "numbers", "organisations", "digits", "negation", "condition"],
    b_curtain,
    [
        L(
            V("{greet}, {name} {g_bol}, परदे नाप से छोटे बन गए।",
              "{greet}, {name} {g_bol}, parde naap se chhote ban gaye.",
              "{greet}, this is {name}; the curtains have been made shorter than the measurement."),
            V("{greet}, मैं {name} {g_bol} {city} से, ऑर्डर {ref} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, order {ref} mera hai.",
              "{greet}, this is {name} from {city}; order {ref} is mine."),
            V("{d1} को {shop} पर {windows} खिड़कियों का ऑर्डर दिया था।",
              "{d1} ko {shop} par {windows} khidkiyon ka order diya tha.",
              "On {d1} I placed an order at {shop} for {windows} windows."),
            V("{name} {g_bol}, आदमी नाप लेकर गया था, फिर भी छोटे आए।",
              "{name} {g_bol}, aadmi naap lekar gaya tha, phir bhi chhote aaye.",
              "This is {name}; a man came and took the measurements, yet they came short."),
        ),
        L(
            V("ऑर्डर संख्या {ref} है और {shop} से लिया था।",
              "Order sankhya {ref} hai aur {shop} se liya tha.",
              "The order number is {ref} and it was placed at {shop}."),
            V("घर {locality} में है, {windows} खिड़कियाँ हैं।",
              "Ghar {locality} mein hai, {windows} khidkiyaan hain.",
              "The house is in {locality} and there are {windows} windows."),
        ),
        L(
            V("कुल {quote} तय हुआ था और {advance} अग्रिम दिया था।",
              "Kul {quote} tay hua tha aur {advance} agrim diya tha.",
              "{quote} was agreed in all and I paid {advance} as advance."),
            V("हर परदा क़रीब आधा फ़ुट छोटा है।",
              "Har parda kareeb aadha foot chhota hai.",
              "Every curtain is about half a foot short."),
        ),
        OPT(
            V("ज़मीन से थोड़ा ऊपर रहना चाहिए था, यही कहा था।",
              "Zameen se thoda oopar rehna chaahiye tha, yahi kaha tha.",
              "They should have just cleared the floor, that is what I said."),
            V("अब बीच में ही लटक रहे हैं।",
              "Ab beech mein hi latak rahe hain.",
              "Now they hang only halfway."),
        ),
        L(
            V("न मैंने नाप ख़ुद दिया, न बाद में कुछ बदला।",
              "Na maine naap khud diya, na baad mein kuch badla.",
              "I neither gave the measurements myself nor changed anything later."),
            V("{ref} पर आपके आदमी का नाप लिखा है।",
              "{ref} par aapke aadmi ka naap likha hai.",
              "The measurement written on {ref} is your man."),
        ),
        OPT(
            V("कपड़ा अच्छा है, इसमें कोई शिकायत नहीं।",
              "Kapda achchha hai, ismein koi shikaayat nahin.",
              "The cloth is good, I have no complaint there."),
            V("सिर्फ़ लंबाई ठीक करनी है।",
              "Sirf lambaai theek karni hai.",
              "Only the length has to be corrected."),
        ),
        OPT(
            V("अगर जोड़ लगाना पड़े, तो वह मुझे पसंद नहीं आएगा।",
              "Agar jod lagaana pade, to wah mujhe pasand nahin aayega.",
              "If a joint has to be added, I will not like it."),
            V("नया कपड़ा लगाना पड़े, तो लगा दीजिए।",
              "Naya kapda lagaana pade, to laga dijiye.",
              "If new cloth has to be used, use it."),
        ),
        OPT(
            V("{d2} को घर में मेहमान आ रहे हैं।",
              "{d2} ko ghar mein mehmaan aa rahe hain.",
              "Guests are coming home on {d2}."),
            V("उससे पहले लग जाने चाहिए।",
              "Usse pehle lag jaane chaahiye.",
              "They should be up before that."),
        ),
        L(
            V("अगर {days} दिन में ठीक नहीं हुए, तो मैं {advance} वापस माँग {g_lunga}।",
              "Agar {days} din mein theek nahin hue, to main {advance} waapas maang {g_lunga}.",
              "If they are not corrected within {days} days, I will ask for {advance} back."),
            V("अगर {quote} में ही सुधार हो जाए, तो बाक़ी पैसा दे {g_dunga}।",
              "Agar {quote} mein hi sudhaar ho jaaye, to baaki paisa de {g_dunga}.",
              "If the correction is done within {quote}, I will pay the balance."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि आदमी कब आएगा।",
              "Kripya {phone} par bata dijiye ki aadmi kab aayega.",
              "Please tell me on {phone} when the man will come."),
            V("{time} के आसपास भेज दीजिए तो मैं घर पर {g_milunga}।",
              "{time} ke aaspaas bhej dijiye to main ghar par {g_milunga}.",
              "Send him around {time} and you will find me at home."),
        ),
    ])


def b_modkitchen(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 6, 30)
    return dict(
        name=name, city=S.pick(rng, E.CITY), company=S.pick(rng, E.COMPANY),
        apartment=S.pick(rng, E.APARTMENT),
        quote=S.lakh_amount(rng, 1, 4)[0],
        paid=rupees(rng.choice([40000, 60000, 85000])),
        ref=S.numeric_code(rng, 10, [4, 3, 3], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        weeks=small(rng.choice([6, 8, 10])),
        days=small(rng.choice([7, 10, 15])), **g)


sc_modkitchen = Scenario(
    "modular_kitchen", "A modular kitchen fitted months behind schedule",
    ["amounts", "organisations", "numbers", "digits", "dates", "condition"],
    b_modkitchen,
    [
        L(
            V("{greet}, {name} {g_bol}, रसोई का काम अब तक अधूरा है।",
              "{greet}, {name} {g_bol}, rasoi ka kaam ab tak adhoora hai.",
              "{greet}, this is {name}; the kitchen work is still unfinished."),
            V("{greet}, मैं {name} {g_bol} {city} से, ऑर्डर {ref} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, order {ref} mera hai.",
              "{greet}, this is {name} from {city}; order {ref} is mine."),
            V("{d1} को {company} से मॉड्यूलर रसोई का सौदा किया था।",
              "{d1} ko {company} se modular rasoi ka sauda kiya tha.",
              "On {d1} I signed for a modular kitchen with {company}."),
            V("{name} {g_bol}, {weeks} हफ़्ते का वादा था, अब तक नहीं लगी।",
              "{name} {g_bol}, {weeks} hafte ka waada tha, ab tak nahin lagi.",
              "This is {name}; {weeks} weeks were promised and it is still not fitted."),
        ),
        L(
            V("ऑर्डर संख्या {ref} है और रक़म {quote} की है।",
              "Order sankhya {ref} hai aur rakam {quote} ki hai.",
              "The order number is {ref} and the amount is {quote}."),
            V("फ़्लैट {apartment} में है, {city} में।",
              "Flat {apartment} mein hai, {city} mein.",
              "The flat is in {apartment}, in {city}."),
        ),
        L(
            V("{paid} पहले ही दे {g_chuka} हूँ।",
              "{paid} pehle hi de {g_chuka} hoon.",
              "I have already paid {paid}."),
            V("चूल्हा और सिंक दोनों अब तक नहीं लगे।",
              "Chulha aur sink donon ab tak nahin lage.",
              "Neither the hob nor the sink has been fitted yet."),
        ),
        OPT(
            V("घर का सारा सामान डिब्बों में पड़ा है।",
              "Ghar ka saara saamaan dibbon mein pada hai.",
              "All the household things are lying in boxes."),
            V("खाना बाहर से मँगाना पड़ रहा है।",
              "Khaana baahar se mangaana pad raha hai.",
              "Food has to be ordered from outside."),
        ),
        L(
            V("न मैंने नक़्शा बदला, न कोई नया सामान जोड़ा।",
              "Na maine naksha badla, na koi naya saamaan joda.",
              "I did not change the design, nor add any new item."),
            V("{ref} पर जो तय था, वही चाहिए।",
              "{ref} par jo tay tha, wahi chaahiye.",
              "What was agreed on {ref} is what I want."),
        ),
        OPT(
            V("आपके मिस्त्री दो दिन आते हैं, फिर गायब हो जाते हैं।",
              "Aapke mistri do din aate hain, phir gaayab ho jaate hain.",
              "Your fitters come for two days and then disappear."),
            V("किसी का फ़ोन भी नहीं लगता।",
              "Kisi ka phone bhi nahin lagta.",
              "Nobody phone even connects."),
        ),
        OPT(
            V("अगर कोई सामान नहीं मिल रहा, तो साफ़ बता दीजिए।",
              "Agar koi saamaan nahin mil raha, to saaf bata dijiye.",
              "If some item is unavailable, say so plainly."),
            V("मैं दूसरा रंग चुन {g_lunga}।",
              "Main doosra rang chun {g_lunga}.",
              "I will pick another colour."),
        ),
        OPT(
            V("{d2} को घर में गृह प्रवेश रखा था।",
              "{d2} ko ghar mein grih pravesh rakha tha.",
              "A house-warming had been arranged for {d2}."),
            V("अब वह टालना पड़ेगा।",
              "Ab wah taalna padega.",
              "Now that will have to be put off."),
        ),
        L(
            V("अगर {days} दिन में काम पूरा नहीं हुआ, तो मैं बाक़ी पैसा रोक {g_lunga}।",
              "Agar {days} din mein kaam poora nahin hua, to main baaki paisa rok {g_lunga}.",
              "If the work is not finished within {days} days, I will hold the balance."),
            V("अगर {d2} तक लग जाए, तो मैं पूरा {quote} चुका {g_dunga}।",
              "Agar {d2} tak lag jaaye, to main poora {quote} chuka {g_dunga}.",
              "If it is fitted by {d2}, I will pay the full {quote}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि कौन-सा काम कब होगा।",
              "Kripya {phone} par bata dijiye ki kaun-sa kaam kab hoga.",
              "Please tell me on {phone} which work will happen when."),
            V("लिखित समय-सारणी {phone} पर भेज दीजिए।",
              "Likhit samay-saarni {phone} par bhej dijiye.",
              "Send a written schedule to {phone}."),
        ),
    ])


def b_ceiling(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 22)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        rate=rupees(rng.choice([65, 80, 95])),
        total=rupees(rng.choice([26000, 34000, 42000])),
        ref=S.numeric_code(rng, 5, [5], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        area=num(rng.choice([320, 400, 450])),
        rooms=small(rng.choice([2, 3, 4])),
        days=small(rng.choice([5, 7, 10])), **g)


sc_ceiling = Scenario(
    "false_ceiling", "Fixing terms for a false ceiling in two rooms",
    ["amounts", "numbers", "digits", "measurements", "negation", "condition"],
    b_ceiling,
    [
        L(
            V("{greet}, {name} {g_bol}, झूठी छत का काम करवाना है।",
              "{greet}, {name} {g_bol}, jhoothi chhat ka kaam karvaana hai.",
              "{greet}, this is {name}; I want a false ceiling put in."),
            V("{greet}, मैं {name} {g_bol} {locality} से बोल {g_raha} हूँ।",
              "{greet}, main {name} {g_bol} {locality} se bol {g_raha} hoon.",
              "{greet}, this is {name} speaking from {locality}."),
            V("{rooms} कमरों में क़रीब {area} वर्ग फ़ुट का काम है।",
              "{rooms} kamron mein kareeb {area} varg foot ka kaam hai.",
              "There is about {area} square feet of work across {rooms} rooms."),
            V("{name} {g_bol}, {city} में हूँ, दाम पूछना {g_chahta}।",
              "{name} {g_bol}, {city} mein hoon, daam poochhna {g_chahta}.",
              "This is {name}; I am in {city} and want to ask the rate."),
        ),
        L(
            V("पहले आपने संदर्भ {ref} पर {rate} प्रति फ़ुट बताया था।",
              "Pehle aapne sandarbh {ref} par {rate} prati foot bataaya tha.",
              "Earlier, under reference {ref}, you quoted {rate} a foot."),
            V("घर {locality} में है, दूसरी मंज़िल पर।",
              "Ghar {locality} mein hai, doosri manzil par.",
              "The house is in {locality}, on the second floor."),
        ),
        L(
            V("{area} फ़ुट के हिसाब से क़रीब {total} बनता है।",
              "{area} foot ke hisaab se kareeb {total} banta hai.",
              "At {area} feet it comes to about {total}."),
            V("इसमें बिजली की तार और पट्टी जुड़ी है या नहीं?",
              "Ismein bijli ki taar aur patti judi hai ya nahin?",
              "Does that include the wiring and the beading or not?"),
        ),
        OPT(
            V("रोशनी की जगह छह-सात रखनी हैं।",
              "Roshni ki jagah chhah-saat rakhni hain.",
              "Six or seven light points have to be left."),
            V("वह ख़र्च भी हिसाब में जोड़ दीजिए।",
              "Wah kharch bhi hisaab mein jod dijiye.",
              "Please add that cost into the estimate too."),
        ),
        L(
            V("न पूरे घर में करवाना है, न बाहर बरामदे में।",
              "Na poore ghar mein karvaana hai, na baahar baraamde mein.",
              "It is not for the whole house, nor for the outside verandah."),
            V("सिर्फ़ {rooms} कमरों में करवाना है।",
              "Sirf {rooms} kamron mein karvaana hai.",
              "Only in {rooms} rooms."),
        ),
        OPT(
            V("घर में बुज़ुर्ग रहते हैं, धूल से तकलीफ़ होती है।",
              "Ghar mein buzurg rehte hain, dhool se takleef hoti hai.",
              "Elderly people live at home and the dust troubles them."),
            V("इसलिए एक-एक कमरा करवाना {g_chahta}।",
              "Isliye ek-ek kamra karvaana {g_chahta}.",
              "So I want it done one room at a time."),
        ),
        OPT(
            V("सामान आप लाएँगे या हमें ख़रीदना पड़ेगा?",
              "Saamaan aap laayenge ya hamen khareedna padega?",
              "Will you bring the material or do we have to buy it?"),
            V("यह साफ़ हो जाए तो हिसाब सही बैठेगा।",
              "Yah saaf ho jaaye to hisaab sahi baithega.",
              "Once that is clear, the estimate will come out right."),
        ),
        OPT(
            V("{days} दिन में काम ख़त्म हो जाना चाहिए।",
              "{days} din mein kaam khatm ho jaana chaahiye.",
              "The work should finish within {days} days."),
            V("इससे ज़्यादा खिंचे, तो मुश्किल हो जाएगी।",
              "Isse zyaada khinche, to mushkil ho jaayegi.",
              "If it drags longer than that, it will become difficult."),
        ),
        L(
            V("अगर {total} से ज़्यादा हुआ, तो मैं नहीं करवा {g_paunga}।",
              "Agar {total} se zyaada hua, to main nahin karvaa {g_paunga}.",
              "If it comes to more than {total}, I will not be able to have it done."),
            V("अगर {rate} पर ही तय हो जाए, तो {d1} से शुरू करवा {g_dunga}।",
              "Agar {rate} par hi tay ho jaaye, to {d1} se shuru karvaa {g_dunga}.",
              "If it is settled at {rate}, I will have it started from {d1}."),
        ),
        L(
            V("कृपया {phone} पर पूरा हिसाब लिखकर भेज दीजिए।",
              "Kripya {phone} par poora hisaab likhkar bhej dijiye.",
              "Please write out the full estimate and send it to {phone}."),
            V("{d2} तक {phone} पर जवाब दे दीजिए।",
              "{d2} tak {phone} par jawaab de dijiye.",
              "Reply on {phone} by {d2}."),
        ),
    ])


def b_tiles(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 20)
    return dict(
        name=name, city=S.pick(rng, E.CITY), shop=S.pick(rng, E.SHOP),
        locality=S.pick(rng, E.LOCALITY),
        rate=rupees(rng.choice([48, 62, 75])),
        total=rupees(rng.choice([19000, 27000, 35000])),
        ref=S.numeric_code(rng, 7, [3, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        boxes=small(rng.choice([18, 24, 30])),
        area=num(rng.choice([380, 420, 520])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_tiles = Scenario(
    "floor_tiles", "Floor tiles delivered in a different shade",
    ["amounts", "numbers", "organisations", "digits", "negation", "self-correction"],
    b_tiles,
    [
        L(
            V("{greet}, {name} {g_bol}, टाइल का रंग अलग निकला।",
              "{greet}, {name} {g_bol}, tile ka rang alag nikla.",
              "{greet}, this is {name}; the tile shade has come out different."),
            V("{greet}, मैं {name} {g_bol} {city} से, बिल {ref} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, bill {ref} mera hai.",
              "{greet}, this is {name} from {city}; bill {ref} is mine."),
            V("{d1} को {shop} से {boxes} डिब्बे मँगवाए थे।",
              "{d1} ko {shop} se {boxes} dibbe mangvaaye the.",
              "On {d1} I ordered {boxes} boxes from {shop}."),
            V("{name} {g_bol}, नमूने से मिलान नहीं हो रहा।",
              "{name} {g_bol}, namoone se milaan nahin ho raha.",
              "This is {name}; they do not match the sample."),
        ),
        L(
            V("बिल संख्या {ref} है और रक़म {total} की है।",
              "Bill sankhya {ref} hai aur rakam {total} ki hai.",
              "The bill number is {ref} and the amount is {total}."),
            V("घर {locality} में है, वहीं सब उतरवाया था।",
              "Ghar {locality} mein hai, wahin sab utarvaaya tha.",
              "The house is in {locality} and everything was unloaded there."),
        ),
        L(
            V("दुकान पर {rate} प्रति फ़ुट तय था।",
              "Dukaan par {rate} prati foot tay tha.",
              "{rate} a foot was agreed at the shop."),
            V("{area} फ़ुट का काम है, इसलिए {boxes} डिब्बे लिए थे।",
              "{area} foot ka kaam hai, isliye {boxes} dibbe liye the.",
              "The work is {area} feet, so I took {boxes} boxes."),
        ),
        OPT(
            V("कुछ डिब्बे गहरे हैं, कुछ हल्के।",
              "Kuch dibbe gehre hain, kuch halke.",
              "Some boxes are darker and some lighter."),
            V("नहीं, सॉरी, आधे से ज़्यादा डिब्बे हल्के हैं।",
              "Nahin, sorry, aadhe se zyaada dibbe halke hain.",
              "No, sorry, more than half the boxes are lighter."),
        ),
        L(
            V("न मैंने दूसरा नमूना चुना, न बाद में बदलवाया।",
              "Na maine doosra namoona chuna, na baad mein badalvaaya.",
              "I neither picked another sample nor had it changed later."),
            V("{ref} पर नमूने का नंबर लिखा है।",
              "{ref} par namoone ka number likha hai.",
              "The sample number is written on {ref}."),
        ),
        OPT(
            V("मिस्त्री ने लगाना शुरू कर दिया था।",
              "Mistri ne lagaana shuru kar diya tha.",
              "The mason had started laying them."),
            V("फ़र्क़ दिखा तो हमने रोक दिया।",
              "Farq dikha to hamne rok diya.",
              "When the difference showed, we stopped him."),
        ),
        OPT(
            V("अगर एक ही बैच की टाइल भेज दीजिए, तो काम चल जाएगा।",
              "Agar ek hi batch ki tile bhej dijiye, to kaam chal jaayega.",
              "If you send tiles from one single batch, it will work."),
            V("बाक़ी डिब्बे मैं वापस कर {g_dunga}।",
              "Baaki dibbe main waapas kar {g_dunga}.",
              "I will return the remaining boxes."),
        ),
        OPT(
            V("मिस्त्री दिहाड़ी पर लगा है, रोज़ का ख़र्च है।",
              "Mistri dihaadi par laga hai, roz ka kharch hai.",
              "The mason is on daily wages, so there is a cost every day."),
            V("इसलिए जल्दी बदलवाना ज़रूरी है।",
              "Isliye jaldi badalvaana zaroori hai.",
              "So getting them replaced quickly matters."),
        ),
        L(
            V("अगर {days} दिन में टाइल नहीं बदली, तो मैं पैसा वापस माँग {g_lunga}।",
              "Agar {days} din mein tile nahin badli, to main paisa waapas maang {g_lunga}.",
              "If the tiles are not replaced within {days} days, I will ask for my money back."),
            V("अगर {d2} तक नया माल आ जाए, तो काम चालू रहेगा।",
              "Agar {d2} tak naya maal aa jaaye, to kaam chaalu rahega.",
              "If the new stock comes by {d2}, the work will keep going."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या हो सकता है।",
              "Kripya {phone} par bata dijiye ki {ref} par kya ho sakta hai.",
              "Please tell me on {phone} what can be done on {ref}."),
            V("गाड़ी भेजने से पहले {phone} पर ख़बर कर दीजिए।",
              "Gaadi bhejne se pehle {phone} par khabar kar dijiye.",
              "Let me know on {phone} before sending the vehicle."),
        ),
    ])


SCENARIOS = [sc_curtain, sc_modkitchen, sc_ceiling, sc_tiles]
