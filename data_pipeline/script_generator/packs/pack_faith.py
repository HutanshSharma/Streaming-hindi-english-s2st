# Temples, trusts and community ceremonies.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, rupees, small


def b_donation(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        relation=S.pick(rng, E.RELATION_M),
        amount=rupees(rng.choice([5100, 11000, 21000, 51000])),
        receipt=S.numeric_code(rng, 8, [4, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        days=small(rng.choice([7, 10, 15])), **g)


sc_donation = Scenario(
    "temple_donation", "A donation receipt not issued for tax purposes",
    ["amounts", "organisations", "dates", "digits", "negation", "condition"],
    b_donation,
    [
        L(
            V("{greet}, {name} {g_bol}, दान की रसीद अभी तक नहीं मिली।",
              "{greet}, {name} {g_bol}, daan ki raseed abhi tak nahin mili.",
              "{greet}, this is {name}; I have still not received the donation receipt."),
            V("{greet}, मैं {name} {g_bol} {city} से, ट्रस्ट के दफ़्तर से बात हो रही है?",
              "{greet}, main {name} {g_bol} {city} se, trust ke daftar se baat ho rahi hai?",
              "{greet}, this is {name} from {city}; am I speaking to the trust office?"),
            V("{d1} को {amount} का दान दिया था।",
              "{d1} ko {amount} ka daan diya tha.",
              "On {d1} I made a donation of {amount}."),
            V("{name} {g_bol}, रसीद संख्या {receipt} मिली थी, पर काग़ज़ नहीं आया।",
              "{name} {g_bol}, raseed sankhya {receipt} mili thi, par kaagaz nahin aaya.",
              "This is {name}; I was given receipt number {receipt}, but no paper came."),
        ),
        L(
            V("रसीद संख्या {receipt} है और रक़म {amount} की है।",
              "Raseed sankhya {receipt} hai aur rakam {amount} ki hai.",
              "The receipt number is {receipt} and the amount is {amount}."),
            V("{locality} वाले मंदिर में, काउंटर पर ही दिया था।",
              "{locality} waale mandir mein, counter par hi diya tha.",
              "At the temple in {locality}, right at the counter."),
        ),
        L(
            V("कर में छूट के लिए मुझे पक्की रसीद चाहिए।",
              "Kar mein chhoot ke liye mujhe pakki raseed chaahiye.",
              "For the tax exemption I need a proper receipt."),
            V("उस पर ट्रस्ट का पंजीकरण नंबर भी लिखा होना चाहिए।",
              "Us par trust ka panjeekaran number bhi likha hona chaahiye.",
              "The trust registration number should be written on it too."),
        ),
        OPT(
            V("मेरे {relation} की याद में यह दान दिया था।",
              "Mere {relation} ki yaad mein yah daan diya tha.",
              "This donation was made in memory of my {relation}."),
            V("नाम भी ठीक लिखा जाना चाहिए।",
              "Naam bhi theek likha jaana chaahiye.",
              "The name should be written correctly as well."),
        ),
        L(
            V("न मैंने नक़द दिया, न किसी और के नाम से।",
              "Na maine nakad diya, na kisi aur ke naam se.",
              "I did not pay cash, nor in anyone else name."),
            V("{amount} बैंक से भेजे थे, पर्ची मेरे पास है।",
              "{amount} bank se bheje the, parchi mere paas hai.",
              "I sent {amount} from the bank, and I have the slip."),
        ),
        OPT(
            V("दफ़्तर दो बार जा {g_chuka} हूँ।",
              "Daftar do baar ja {g_chuka} hoon.",
              "I have been to the office twice."),
            V("हर बार कहा जाता है कि बाद में आ जाइए।",
              "Har baar kaha jaata hai ki baad mein aa jaaiye.",
              "Each time I am told to come later."),
        ),
        OPT(
            V("{d2} तक काग़ज़ जमा करने हैं।",
              "{d2} tak kaagaz jama karne hain.",
              "The papers have to be filed by {d2}."),
            V("उसके बाद रसीद का कोई फ़ायदा नहीं रहेगा।",
              "Uske baad raseed ka koi faayda nahin rahega.",
              "After that the receipt will be of no use."),
        ),
        OPT(
            V("अगर डाक से भेजनी हो, तो पता लिख {g_dunga}।",
              "Agar daak se bhejni ho, to pata likh {g_dunga}.",
              "If it has to be posted, I will write down the address."),
            V("या मैं ख़ुद आकर ले {g_lunga}।",
              "Ya main khud aakar le {g_lunga}.",
              "Or I will come and collect it myself."),
        ),
        L(
            V("अगर {days} दिन में रसीद नहीं मिली, तो मुझे लिखकर देना पड़ेगा।",
              "Agar {days} din mein raseed nahin mili, to mujhe likhkar dena padega.",
              "If the receipt does not come within {days} days, I will have to put it in writing."),
            V("अगर {receipt} के नाम पर काग़ज़ बन जाए, तो काम हो जाएगा।",
              "Agar {receipt} ke naam par kaagaz ban jaaye, to kaam ho jaayega.",
              "If the paper is made against {receipt}, the matter is done."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि रसीद कब तैयार होगी।",
              "Kripya {phone} par bata dijiye ki raseed kab taiyaar hogi.",
              "Please tell me on {phone} when the receipt will be ready."),
            V("तैयार हो जाए तो {phone} पर ख़बर कर दीजिए।",
              "Taiyaar ho jaaye to {phone} par khabar kar dijiye.",
              "Once it is ready, let me know on {phone}."),
        ),
    ])


def b_annadaan(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, city=S.pick(rng, E.CITY), dish=S.pick(rng, E.DISH),
        sweet=S.pick(rng, E.SWEET),
        amount=rupees(rng.choice([8000, 15000, 25000])),
        people=num(rng.choice([150, 200, 300, 500])),
        ref=S.numeric_code(rng, 6, [6], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([10, 11]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([3, 5, 7])), **g)


sc_annadaan = Scenario(
    "community_meal", "Arranging a community meal at a temple kitchen",
    ["numbers", "amounts", "times", "digits", "food", "condition"],
    b_annadaan,
    [
        L(
            V("{greet}, {name} {g_bol}, भंडारे की बुकिंग करानी है।",
              "{greet}, {name} {g_bol}, bhandaare ki booking karaani hai.",
              "{greet}, this is {name}; I want to book a community meal."),
            V("{greet}, मैं {name} {g_bol} {city} से, रसोई के बारे में पूछना है।",
              "{greet}, main {name} {g_bol} {city} se, rasoi ke baare mein poochhna hai.",
              "{greet}, this is {name} from {city}; I want to ask about the kitchen."),
            V("{d1} को {people} लोगों का खाना बनवाना है।",
              "{d1} ko {people} logon ka khaana banvaana hai.",
              "On {d1} food has to be made for {people} people."),
            V("{name} {g_bol}, {time} से भोजन शुरू करना {g_chahta}।",
              "{name} {g_bol}, {time} se bhojan shuru karna {g_chahta}.",
              "This is {name}; I want the meal to start from {time}."),
        ),
        L(
            V("संदर्भ {ref} पर पिछली बार भी बुकिंग हुई थी।",
              "Sandarbh {ref} par pichhli baar bhi booking hui thi.",
              "A booking was made last time too, under reference {ref}."),
            V("{people} की गिनती में बच्चे भी जोड़ लिए हैं।",
              "{people} ki ginti mein bachche bhi jod liye hain.",
              "Children are included in the count of {people}."),
        ),
        L(
            V("खाने में {dish} और {sweet} रखना {g_chahta}।",
              "Khaane mein {dish} aur {sweet} rakhna {g_chahta}.",
              "I want {dish} and {sweet} in the meal."),
            V("कुल ख़र्च क़रीब {amount} बताया गया था।",
              "Kul kharch kareeb {amount} bataaya gaya tha.",
              "The total cost was quoted at about {amount}."),
        ),
        OPT(
            V("बर्तन और पंडाल आपकी तरफ़ से मिलेंगे या नहीं?",
              "Bartan aur pandaal aapki taraf se milenge ya nahin?",
              "Will the utensils and the marquee come from your side or not?"),
            V("यह साफ़ हो जाए तो हिसाब लगा {g_lunga}।",
              "Yah saaf ho jaaye to hisaab laga {g_lunga}.",
              "Once that is clear, I will work out the cost."),
        ),
        L(
            V("न प्याज़ चाहिए, न लहसुन, यह पहले बता {g_deta} हूँ।",
              "Na pyaaz chaahiye, na lahsun, yah pehle bata {g_deta} hoon.",
              "No onion and no garlic, I am saying this in advance."),
            V("{time} से पहले सब तैयार हो जाना चाहिए।",
              "{time} se pehle sab taiyaar ho jaana chaahiye.",
              "Everything should be ready before {time}."),
        ),
        OPT(
            V("पिछली बार {people} से ज़्यादा लोग आ गए थे।",
              "Pichhli baar {people} se zyaada log aa gaye the.",
              "Last time more people came than {people}."),
            V("इस बार थोड़ा ज़्यादा बनवा लेना ठीक रहेगा।",
              "Is baar thoda zyaada banvaa lena theek rahega.",
              "This time it will be better to have a little extra made."),
        ),
        OPT(
            V("{amount} में सेवा करने वालों का ख़र्च जुड़ा है या अलग?",
              "{amount} mein seva karne waalon ka kharch juda hai ya alag?",
              "Does {amount} include the helpers cost, or is it separate?"),
            V("यह भी बता दीजिए तो अच्छा रहेगा।",
              "Yah bhi bata dijiye to achchha rahega.",
              "It would be good if you told me that too."),
        ),
        OPT(
            V("{d2} को मैं पैसा जमा करा {g_dunga}।",
              "{d2} ko main paisa jama kara {g_dunga}.",
              "I will deposit the money on {d2}."),
            V("रसीद उसी दिन ले {g_lunga}।",
              "Raseed usi din le {g_lunga}.",
              "I will take the receipt the same day."),
        ),
        L(
            V("अगर {days} दिन में पक्का नहीं हुआ, तो तारीख़ निकल जाएगी।",
              "Agar {days} din mein pakka nahin hua, to taareekh nikal jaayegi.",
              "If it is not confirmed within {days} days, the date will pass."),
            V("अगर {ref} के हिसाब से ही दाम रहे, तो मैं आज हाँ कर {g_dunga}।",
              "Agar {ref} ke hisaab se hi daam rahe, to main aaj haan kar {g_dunga}.",
              "If the rate stays as in {ref}, I will confirm today."),
        ),
        L(
            V("कृपया {phone} पर पूरा हिसाब भेज दीजिए।",
              "Kripya {phone} par poora hisaab bhej dijiye.",
              "Please send the full estimate to {phone}."),
            V("{phone} पर बता दीजिए कि {d1} ख़ाली है या नहीं।",
              "{phone} par bata dijiye ki {d1} khaali hai ya nahin.",
              "Tell me on {phone} whether {d1} is free or not."),
        ),
    ])


def b_kirtan(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 22)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        amount=rupees(rng.choice([4000, 7500, 12000])),
        advance=rupees(rng.choice([1000, 2000, 3000])),
        ref=S.numeric_code(rng, 7, [3, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([6, 7]), rng.choice([0, 30]), "shaam"),
        hours=small(rng.choice([2, 3, 4])),
        days=small(rng.choice([2, 3, 5])), **g)


sc_kirtan = Scenario(
    "kirtan_booking", "Booking singers for an evening gathering at home",
    ["amounts", "times", "numbers", "digits", "negation", "condition"],
    b_kirtan,
    [
        L(
            V("{greet}, {name} {g_bol}, घर पर कीर्तन करवाना है।",
              "{greet}, {name} {g_bol}, ghar par keertan karvaana hai.",
              "{greet}, this is {name}; I want to arrange a kirtan at home."),
            V("{greet}, मैं {name} {g_bol} {locality} से बोल {g_raha} हूँ।",
              "{greet}, main {name} {g_bol} {locality} se bol {g_raha} hoon.",
              "{greet}, this is {name} speaking from {locality}."),
            V("{d1} को {time} से क़रीब {hours} घंटे का कार्यक्रम है।",
              "{d1} ko {time} se kareeb {hours} ghante ka kaaryakram hai.",
              "On {d1} there is a programme of about {hours} hours from {time}."),
            V("{name} {g_bol}, {city} में हूँ, मंडली की ज़रूरत है।",
              "{name} {g_bol}, {city} mein hoon, mandli ki zaroorat hai.",
              "This is {name}; I am in {city} and need a group of singers."),
        ),
        L(
            V("पिछली बार संदर्भ {ref} पर बुकिंग करवाई थी।",
              "Pichhli baar sandarbh {ref} par booking karvaayi thi.",
              "Last time I booked under reference {ref}."),
            V("घर {locality} में है, तीसरी मंज़िल पर।",
              "Ghar {locality} mein hai, teesri manzil par.",
              "The house is in {locality}, on the third floor."),
        ),
        L(
            V("पूरे कार्यक्रम का {amount} बताया गया था।",
              "Poore kaaryakram ka {amount} bataaya gaya tha.",
              "{amount} was quoted for the whole programme."),
            V("{advance} अग्रिम देना होगा, ऐसा सुना था।",
              "{advance} agrim dena hoga, aisa suna tha.",
              "I had heard that {advance} has to be paid in advance."),
        ),
        OPT(
            V("साज़ और माइक आप लाएँगे या हमें रखना पड़ेगा?",
              "Saaz aur mic aap laayenge ya hamen rakhna padega?",
              "Will you bring the instruments and mic, or do we have to arrange them?"),
            V("बिजली का इंतज़ाम हमारी तरफ़ से रहेगा।",
              "Bijli ka intezaam hamaari taraf se rahega.",
              "The power arrangement will be from our side."),
        ),
        L(
            V("न ज़्यादा आवाज़ चाहिए, न देर रात तक।",
              "Na zyaada aawaaz chaahiye, na der raat tak.",
              "We want neither too much volume nor a very late finish."),
            V("{hours} घंटे में समाप्त हो जाना चाहिए।",
              "{hours} ghante mein samaapt ho jaana chaahiye.",
              "It should finish within {hours} hours."),
        ),
        OPT(
            V("पड़ोस में छोटे बच्चे हैं, इसलिए यह कह {g_raha} हूँ।",
              "Pados mein chhote bachche hain, isliye yah keh {g_raha} hoon.",
              "There are small children next door, which is why I am saying this."),
            V("{time} के बाद आवाज़ धीमी रखनी होगी।",
              "{time} ke baad aawaaz dheemi rakhni hogi.",
              "After {time} the volume will have to be kept low."),
        ),
        OPT(
            V("कितने लोग आएँगे, यह भी बता दीजिए।",
              "Kitne log aayenge, yah bhi bata dijiye.",
              "Do tell me how many people will come."),
            V("बैठने का इंतज़ाम उसी हिसाब से कर {g_lunga}।",
              "Baithne ka intezaam usi hisaab se kar {g_lunga}.",
              "I will arrange the seating accordingly."),
        ),
        OPT(
            V("{advance} आज ही भेज {g_sakta}।",
              "{advance} aaj hi bhej {g_sakta}.",
              "I can send {advance} today itself."),
            V("बाक़ी {d1} को दे {g_dunga}।",
              "Baaki {d1} ko de {g_dunga}.",
              "I will give the rest on {d1}."),
        ),
        L(
            V("अगर {days} दिन में पक्का नहीं हुआ, तो किसी और से पूछ {g_lunga}।",
              "Agar {days} din mein pakka nahin hua, to kisi aur se poochh {g_lunga}.",
              "If it is not confirmed within {days} days, I will ask someone else."),
            V("अगर {amount} में ही बात बने, तो {d2} को ही तय कर देते हैं।",
              "Agar {amount} mein hi baat bane, to {d2} ko hi tay kar dete hain.",
              "If it settles at {amount}, let us fix it on {d2} itself."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {d1} ख़ाली है या नहीं।",
              "Kripya {phone} par bata dijiye ki {d1} khaali hai ya nahin.",
              "Please tell me on {phone} whether {d1} is free."),
            V("तय हो जाए तो {phone} पर संदेश भेज दीजिए।",
              "Tay ho jaaye to {phone} par sandesh bhej dijiye.",
              "Once fixed, send a message to {phone}."),
        ),
    ])


def b_truststudy(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 6, 28)
    return dict(
        name=name, city=S.pick(rng, E.CITY), school=S.pick(rng, E.SCHOOL),
        relation=S.pick(rng, E.RELATION_F),
        amount=rupees(rng.choice([6000, 10000, 15000])),
        fee=rupees(rng.choice([18000, 24000, 32000])),
        ref=S.numeric_code(rng, 9, [4, 5], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        days=small(rng.choice([7, 10, 12])), **g)


sc_truststudy = Scenario(
    "trust_scholarship", "A trust study grant still not released",
    ["amounts", "organisations", "dates", "digits", "negation", "condition"],
    b_truststudy,
    [
        L(
            V("{greet}, {name} {g_bol}, ट्रस्ट की छात्रवृत्ति के बारे में पूछना है।",
              "{greet}, {name} {g_bol}, trust ki chhaatravritti ke baare mein poochhna hai.",
              "{greet}, this is {name}; I want to ask about the trust scholarship."),
            V("{greet}, मैं {name} {g_bol} {city} से, आवेदन {ref} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, aavedan {ref} mera hai.",
              "{greet}, this is {name} from {city}; application {ref} is mine."),
            V("{d1} को आवेदन जमा किया था, अब तक पैसा नहीं आया।",
              "{d1} ko aavedan jama kiya tha, ab tak paisa nahin aaya.",
              "I submitted the application on {d1} and no money has come yet."),
            V("{name} {g_bol}, मेरी {relation} की पढ़ाई का मामला है।",
              "{name} {g_bol}, meri {relation} ki padhaai ka maamla hai.",
              "This is {name}; it is about my {relation} studies."),
        ),
        L(
            V("आवेदन संख्या {ref} है और रक़म {amount} की है।",
              "Aavedan sankhya {ref} hai aur rakam {amount} ki hai.",
              "The application number is {ref} and the amount is {amount}."),
            V("{school} में दाख़िला हो चुका है।",
              "{school} mein daakhila ho chuka hai.",
              "Admission at {school} is already done."),
        ),
        L(
            V("वहाँ की फ़ीस {fee} है, {d2} तक जमा करनी है।",
              "Wahaan ki fees {fee} hai, {d2} tak jama karni hai.",
              "The fee there is {fee} and has to be paid by {d2}."),
            V("आमदनी का काग़ज़ और अंक-पत्र दोनों जमा कर दिए थे।",
              "Aamdani ka kaagaz aur ank-patra donon jama kar diye the.",
              "I had submitted both the income paper and the marksheet."),
        ),
        OPT(
            V("ट्रस्ट के दफ़्तर में एक बार जा {g_chuka} हूँ।",
              "Trust ke daftar mein ek baar ja {g_chuka} hoon.",
              "I have been to the trust office once."),
            V("वहाँ कहा गया कि सूची बन रही है।",
              "Wahaan kaha gaya ki soochi ban rahi hai.",
              "There I was told the list is being prepared."),
        ),
        L(
            V("न कोई काग़ज़ बाक़ी है, न कोई हस्ताक्षर छूटा है।",
              "Na koi kaagaz baaki hai, na koi hastaakshar chhoota hai.",
              "No paper is pending, and no signature was missed."),
            V("{ref} पर सब कुछ पूरा दिख रहा है।",
              "{ref} par sab kuch poora dikh raha hai.",
              "Everything shows as complete on {ref}."),
        ),
        OPT(
            V("{fee} इतनी बड़ी रक़म है कि एक साथ देना मुश्किल है।",
              "{fee} itni badi rakam hai ki ek saath dena mushkil hai.",
              "{fee} is such a large sum that paying it at once is hard."),
            V("इसीलिए मदद के लिए आवेदन किया था।",
              "Isiliye madad ke liye aavedan kiya tha.",
              "That is why I applied for help."),
        ),
        OPT(
            V("अगर पूरी रक़म न मिले, तो आधी भी चल जाएगी।",
              "Agar poori rakam na mile, to aadhi bhi chal jaayegi.",
              "If the full amount cannot come, even half will do."),
            V("बाक़ी मैं किसी तरह जुटा {g_lunga}।",
              "Baaki main kisi tarah jutaa {g_lunga}.",
              "I will somehow gather the rest."),
        ),
        OPT(
            V("{school} वाले {d2} के बाद नाम काट देंगे।",
              "{school} waale {d2} ke baad naam kaat denge.",
              "The people at {school} will strike the name off after {d2}."),
            V("इसलिए जल्दी बताना ज़रूरी है।",
              "Isliye jaldi bataana zaroori hai.",
              "That is why letting me know quickly matters."),
        ),
        L(
            V("अगर {days} दिन में पैसा नहीं आया, तो दाख़िला ख़तरे में पड़ जाएगा।",
              "Agar {days} din mein paisa nahin aaya, to daakhila khatre mein pad jaayega.",
              "If the money does not come within {days} days, the admission will be at risk."),
            V("अगर {amount} {d2} से पहले आ जाए, तो काम बन जाएगा।",
              "Agar {amount} {d2} se pehle aa jaaye, to kaam ban jaayega.",
              "If {amount} comes before {d2}, it will work out."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} कहाँ तक पहुँचा है।",
              "Kripya {phone} par bata dijiye ki {ref} kahaan tak pahuncha hai.",
              "Please tell me on {phone} how far {ref} has got."),
            V("सूची निकले तो {phone} पर ख़बर कर दीजिए।",
              "Soochi nikle to {phone} par khabar kar dijiye.",
              "When the list comes out, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_donation, sc_annadaan, sc_kirtan, sc_truststudy]
