# Civic, fifth set: bus shelter, public tap, playground, community hall.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, rupees, small


def b_shelter(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 22)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        dept=S.pick(rng, E.DEPARTMENT), school=S.pick(rng, E.SCHOOL),
        ref=S.numeric_code(rng, 8, [4, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([7, 8]), rng.choice([0, 30]), "subah"),
        months=small(rng.choice([4, 6, 9])),
        days=small(rng.choice([7, 10, 15])), **g)


sc_shelter = Scenario(
    "bus_shelter", "A broken bus shelter leaving schoolchildren in the rain",
    ["organisations", "times", "dates", "digits", "negation", "condition"],
    b_shelter,
    [
        L(
            V("{greet}, {name} {g_bol}, बस का शेड टूटा पड़ा है।",
              "{greet}, {name} {g_bol}, bus ka shed toota pada hai.",
              "{greet}, this is {name}; the bus shelter is lying broken."),
            V("{greet}, मैं {name} {g_bol} {locality} से, शिकायत {ref} मेरी है।",
              "{greet}, main {name} {g_bol} {locality} se, shikaayat {ref} meri hai.",
              "{greet}, this is {name} from {locality}; complaint {ref} is mine."),
            V("{d1} को {dept} में शिकायत दर्ज करवाई थी।",
              "{d1} ko {dept} mein shikaayat darj karvaayi thi.",
              "On {d1} I registered a complaint at {dept}."),
            V("{name} {g_bol}, {months} महीने हो गए, कोई नहीं आया।",
              "{name} {g_bol}, {months} maheene ho gaye, koi nahin aaya.",
              "This is {name}; {months} months have passed and nobody has come."),
        ),
        L(
            V("शिकायत संख्या {ref} है और {locality} के चौराहे की है।",
              "Shikaayat sankhya {ref} hai aur {locality} ke chauraahe ki hai.",
              "The complaint number is {ref} and it is about the crossing in {locality}."),
            V("छत की चादर उड़ चुकी है, बैठने की जगह टूटी है।",
              "Chhat ki chaadar ud chuki hai, baithne ki jagah tooti hai.",
              "The roof sheet has blown off and the seating is broken."),
        ),
        L(
            V("सुबह {time} पर वहाँ बच्चे खड़े रहते हैं।",
              "Subah {time} par wahaan bachche khade rehte hain.",
              "Children stand there at {time} in the morning."),
            V("{school} की बस वहीं से लगती है।",
              "{school} ki bus wahin se lagti hai.",
              "The {school} bus picks up from there."),
        ),
        OPT(
            V("बारिश में सब भीग जाते हैं।",
              "Baarish mein sab bheeg jaate hain.",
              "In the rain everyone gets drenched."),
            V("धूप में छाया भी नहीं रहती।",
              "Dhoop mein chhaaya bhi nahin rehti.",
              "In the sun there is no shade either."),
        ),
        L(
            V("न किसी ने तोड़ा, न कोई काम चल रहा है।",
              "Na kisi ne toda, na koi kaam chal raha hai.",
              "Nobody broke it, and no work is going on."),
            V("आँधी में अपने आप गिरा था।",
              "Aandhi mein apne aap gira tha.",
              "It had come down on its own in a storm."),
        ),
        OPT(
            V("मोहल्ले के बीस लोगों ने दस्तख़त किए थे।",
              "Mohalle ke bees logon ne dastakhat kiye the.",
              "Twenty people from the neighbourhood had signed."),
            V("वह काग़ज़ भी जमा किया था।",
              "Wah kaagaz bhi jama kiya tha.",
              "That paper was submitted as well."),
        ),
        OPT(
            V("अगर पूरा शेड नहीं बन सकता, तो चादर डाल दीजिए।",
              "Agar poora shed nahin ban sakta, to chaadar daal dijiye.",
              "If the whole shelter cannot be rebuilt, put a sheet on it."),
            V("इतना भी बहुत रहेगा।",
              "Itna bhi bahut rahega.",
              "Even that will be plenty."),
        ),
        OPT(
            V("{d2} से बारिश शुरू हो जाएगी।",
              "{d2} se baarish shuru ho jaayegi.",
              "The rains will start from {d2}."),
            V("उससे पहले काम हो जाना चाहिए।",
              "Usse pehle kaam ho jaana chaahiye.",
              "The work should be done before that."),
        ),
        L(
            V("अगर {days} दिन में काम शुरू नहीं हुआ, तो हम पार्षद के पास जाएँगे।",
              "Agar {days} din mein kaam shuru nahin hua, to hum paarshad ke paas jaayenge.",
              "If the work does not start within {days} days, we will go to the councillor."),
            V("अगर {ref} पर कोई आदमी देख ले, तो बात बन जाएगी।",
              "Agar {ref} par koi aadmi dekh le, to baat ban jaayegi.",
              "If someone inspects {ref}, it will get sorted."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} किसके पास है।",
              "Kripya {phone} par bata dijiye ki {ref} kiske paas hai.",
              "Please tell me on {phone} who is holding {ref}."),
            V("काम शुरू हो तो {phone} पर ख़बर कर दीजिए।",
              "Kaam shuru ho to {phone} par khabar kar dijiye.",
              "When the work starts, let me know on {phone}."),
        ),
    ])


def b_publictap(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, city=S.pick(rng, E.CITY), village=S.pick(rng, E.VILLAGE),
        dept=S.pick(rng, E.DEPARTMENT),
        ref=S.numeric_code(rng, 9, [4, 5], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([5, 6]), rng.choice([0, 30]), "subah"),
        families=small(rng.choice([20, 30, 40])),
        weeks=small(rng.choice([3, 5, 7])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_publictap = Scenario(
    "public_tap", "A shared street tap dry for weeks",
    ["organisations", "times", "numbers", "digits", "negation", "condition"],
    b_publictap,
    [
        L(
            V("{greet}, {name} {g_bol}, गली का सार्वजनिक नल सूखा पड़ा है।",
              "{greet}, {name} {g_bol}, gali ka saarvajanik nal sookha pada hai.",
              "{greet}, this is {name}; the public tap in our lane is lying dry."),
            V("{greet}, मैं {name} {g_bol} {village} से, शिकायत {ref} मेरी है।",
              "{greet}, main {name} {g_bol} {village} se, shikaayat {ref} meri hai.",
              "{greet}, this is {name} from {village}; complaint {ref} is mine."),
            V("{d1} से एक बूँद पानी नहीं आया।",
              "{d1} se ek boond paani nahin aaya.",
              "Not a drop of water has come since {d1}."),
            V("{name} {g_bol}, {families} घर उसी नल पर निर्भर हैं।",
              "{name} {g_bol}, {families} ghar usi nal par nirbhar hain.",
              "This is {name}; {families} households depend on that one tap."),
        ),
        L(
            V("शिकायत संख्या {ref} है और {dept} में दर्ज है।",
              "Shikaayat sankhya {ref} hai aur {dept} mein darj hai.",
              "The complaint number is {ref} and it is lodged at {dept}."),
            V("{weeks} हफ़्ते से यही हाल है।",
              "{weeks} hafte se yahi haal hai.",
              "It has been like this for {weeks} weeks."),
        ),
        L(
            V("पहले सुबह {time} पर पानी आता था।",
              "Pehle subah {time} par paani aata tha.",
              "Earlier water used to come at {time} in the morning."),
            V("अब औरतें दूर से भरकर लाती हैं।",
              "Ab aurten door se bharkar laati hain.",
              "Now the women fetch it from far away."),
        ),
        OPT(
            V("एक बार आदमी आया था, नल खोलकर चला गया।",
              "Ek baar aadmi aaya tha, nal kholkar chala gaya.",
              "A man came once, opened the tap and left."),
            V("उसके बाद कोई नहीं आया।",
              "Uske baad koi nahin aaya.",
              "After that nobody came."),
        ),
        L(
            V("न नल टूटा है, न किसी ने बंद किया है।",
              "Na nal toota hai, na kisi ne band kiya hai.",
              "The tap is not broken, and nobody has shut it."),
            V("लाइन में ही पानी नहीं आ रहा।",
              "Line mein hi paani nahin aa raha.",
              "The water is simply not coming in the line."),
        ),
        OPT(
            V("गर्मी में हालत और ख़राब हो जाती है।",
              "Garmi mein haalat aur kharaab ho jaati hai.",
              "In the summer the situation gets worse."),
            V("जानवरों के लिए भी पानी नहीं बचता।",
              "Jaanvaron ke liye bhi paani nahin bachta.",
              "There is not even water left for the animals."),
        ),
        OPT(
            V("अगर टैंकर भेज दीजिए, तो कुछ दिन चल जाएगा।",
              "Agar tanker bhej dijiye, to kuch din chal jaayega.",
              "If you send a tanker, it will serve for a few days."),
            V("पर लाइन भी ठीक करनी पड़ेगी।",
              "Par line bhi theek karni padegi.",
              "But the line will have to be fixed too."),
        ),
        OPT(
            V("{d2} को पंचायत की बैठक है।",
              "{d2} ko panchaayat ki baithak hai.",
              "There is a panchayat meeting on {d2}."),
            V("वहाँ भी यह बात रखी जाएगी।",
              "Wahaan bhi yah baat rakhi jaayegi.",
              "This will be raised there as well."),
        ),
        L(
            V("अगर {days} दिन में पानी नहीं आया, तो हम सब दफ़्तर आएँगे।",
              "Agar {days} din mein paani nahin aaya, to hum sab daftar aayenge.",
              "If water does not come within {days} days, all of us will come to the office."),
            V("अगर {ref} पर काम हो जाए, तो {families} घरों को राहत मिलेगी।",
              "Agar {ref} par kaam ho jaaye, to {families} gharon ko raahat milegi.",
              "If the work on {ref} is done, {families} households will get relief."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि कब आदमी आएगा।",
              "Kripya {phone} par bata dijiye ki kab aadmi aayega.",
              "Please tell me on {phone} when a man will come."),
            V("पानी आने लगे तो {phone} पर ख़बर कर दीजिए।",
              "Paani aane lage to {phone} par khabar kar dijiye.",
              "When water starts coming, let me know on {phone}."),
        ),
    ])


def b_playground(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 22)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        dept=S.pick(rng, E.DEPARTMENT),
        ref=S.numeric_code(rng, 7, [3, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([5, 6]), rng.choice([0, 30]), "shaam"),
        children=small(rng.choice([25, 40, 60])),
        months=small(rng.choice([5, 8, 11])),
        days=small(rng.choice([7, 10, 15])), **g)


sc_playground = Scenario(
    "playground_upkeep", "A neighbourhood playground left unusable",
    ["organisations", "times", "numbers", "digits", "negation", "condition"],
    b_playground,
    [
        L(
            V("{greet}, {name} {g_bol}, मोहल्ले का खेल का मैदान बेकार पड़ा है।",
              "{greet}, {name} {g_bol}, mohalle ka khel ka maidaan bekaar pada hai.",
              "{greet}, this is {name}; the neighbourhood playground is lying unusable."),
            V("{greet}, मैं {name} {g_bol} {locality} से, शिकायत {ref} मेरी है।",
              "{greet}, main {name} {g_bol} {locality} se, shikaayat {ref} meri hai.",
              "{greet}, this is {name} from {locality}; complaint {ref} is mine."),
            V("{d1} को {dept} में अर्ज़ी दी थी।",
              "{d1} ko {dept} mein arzi di thi.",
              "On {d1} I filed an application at {dept}."),
            V("{name} {g_bol}, {months} महीने हो गए, कुछ नहीं हुआ।",
              "{name} {g_bol}, {months} maheene ho gaye, kuch nahin hua.",
              "This is {name}; {months} months have passed and nothing has happened."),
        ),
        L(
            V("शिकायत संख्या {ref} है और {locality} के मैदान की है।",
              "Shikaayat sankhya {ref} hai aur {locality} ke maidaan ki hai.",
              "The complaint number is {ref} and it is about the ground in {locality}."),
            V("झूले टूटे हैं और घास में काँटे भर गए हैं।",
              "Jhoole toote hain aur ghaas mein kaante bhar gaye hain.",
              "The swings are broken and the grass is full of thorns."),
        ),
        L(
            V("शाम {time} पर क़रीब {children} बच्चे वहाँ आते हैं।",
              "Shaam {time} par kareeb {children} bachche wahaan aate hain.",
              "At {time} in the evening about {children} children come there."),
            V("उनके लिए खेलने की जगह नहीं बची।",
              "Unke liye khelne ki jagah nahin bachi.",
              "There is no place left for them to play."),
        ),
        OPT(
            V("एक कोने में कचरा डाला जा रहा है।",
              "Ek kone mein kachra daala ja raha hai.",
              "Rubbish is being dumped in one corner."),
            V("उससे बदबू भी आती है।",
              "Usse badboo bhi aati hai.",
              "It gives off a bad smell too."),
        ),
        L(
            V("न हमने कभी शिकायत में झूठ लिखा, न कोई क़ब्ज़ा किया।",
              "Na hamne kabhi shikaayat mein jhooth likha, na koi qabza kiya.",
              "We never wrote anything false in a complaint, nor encroached."),
            V("{ref} में सब सही लिखा था।",
              "{ref} mein sab sahi likha tha.",
              "Everything written in {ref} was correct."),
        ),
        OPT(
            V("एक बच्चे को टूटे झूले से चोट लग गई थी।",
              "Ek bachche ko toote jhoole se chot lag gayi thi.",
              "A child had been hurt by the broken swing."),
            V("तब से मुझे डर लगता है।",
              "Tab se mujhe dar lagta hai.",
              "Since then I have been worried."),
        ),
        OPT(
            V("अगर नए झूले नहीं लग सकते, तो टूटे हटा दीजिए।",
              "Agar naye jhoole nahin lag sakte, to toote hata dijiye.",
              "If new swings cannot be put in, at least remove the broken ones."),
            V("घास कटवा दीजिए तो बच्चे दौड़ {g_sakta} हैं।",
              "Ghaas katvaa dijiye to bachche daud {g_sakta} hain.",
              "Have the grass cut and the children can run about."),
        ),
        OPT(
            V("मोहल्ले के लोग सफ़ाई में हाथ बँटा {g_sakta} हैं।",
              "Mohalle ke log safaai mein haath banta {g_sakta} hain.",
              "The people of the neighbourhood can help with the cleaning."),
            V("बस सामान और गाड़ी भिजवा दीजिए।",
              "Bas saamaan aur gaadi bhijva dijiye.",
              "Just send the tools and a vehicle."),
        ),
        L(
            V("अगर {days} दिन में कुछ नहीं हुआ, तो हम लिखकर पार्षद को देंगे।",
              "Agar {days} din mein kuch nahin hua, to hum likhkar paarshad ko denge.",
              "If nothing happens within {days} days, we will give it in writing to the councillor."),
            V("अगर {d2} तक सफ़ाई हो जाए, तो बच्चे खेलने लगेंगे।",
              "Agar {d2} tak safaai ho jaaye, to bachche khelne lagenge.",
              "If the cleaning is done by {d2}, the children will start playing."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki {ref} par kya tay hua.",
              "Please tell me on {phone} what was decided on {ref}."),
            V("गाड़ी भेजने से पहले {phone} पर ख़बर कर दीजिए।",
              "Gaadi bhejne se pehle {phone} par khabar kar dijiye.",
              "Let me know on {phone} before sending a vehicle."),
        ),
    ])


def b_hall(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        dept=S.pick(rng, E.DEPARTMENT),
        rent=rupees(rng.choice([3000, 5000, 8000])),
        deposit=rupees(rng.choice([2000, 3000, 5000])),
        ref=S.numeric_code(rng, 6, [6], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        people=num(rng.choice([80, 120, 200])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_hall = Scenario(
    "community_hall", "Booking a community hall and getting the terms in writing",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_hall,
    [
        L(
            V("{greet}, {name} {g_bol}, सामुदायिक भवन बुक करवाना है।",
              "{greet}, {name} {g_bol}, saamudaayik bhavan book karvaana hai.",
              "{greet}, this is {name}; I want to book the community hall."),
            V("{greet}, मैं {name} {g_bol} {locality} से बोल {g_raha} हूँ।",
              "{greet}, main {name} {g_bol} {locality} se bol {g_raha} hoon.",
              "{greet}, this is {name} speaking from {locality}."),
            V("{d1} को एक कार्यक्रम रखना है, {people} लोग आएँगे।",
              "{d1} ko ek kaaryakram rakhna hai, {people} log aayenge.",
              "There is a function to hold on {d1} and {people} people will come."),
            V("{name} {g_bol}, {city} में हूँ, किराया पूछना {g_chahta}।",
              "{name} {g_bol}, {city} mein hoon, kiraaya poochhna {g_chahta}.",
              "This is {name}; I am in {city} and want to ask the rent."),
        ),
        L(
            V("पहले संदर्भ {ref} पर बात हुई थी।",
              "Pehle sandarbh {ref} par baat hui thi.",
              "We had spoken earlier under reference {ref}."),
            V("भवन {locality} में ही है, {dept} के अधीन।",
              "Bhavan {locality} mein hi hai, {dept} ke adheen.",
              "The hall is in {locality} itself, under {dept}."),
        ),
        L(
            V("एक दिन का किराया {rent} बताया गया था।",
              "Ek din ka kiraaya {rent} bataaya gaya tha.",
              "The rent quoted was {rent} for one day."),
            V("ऊपर से {deposit} जमानत भी देनी होगी।",
              "Oopar se {deposit} zamaanat bhi deni hogi.",
              "On top of that a deposit of {deposit} has to be given."),
        ),
        OPT(
            V("बिजली और पानी का ख़र्च इसमें जुड़ा है या अलग?",
              "Bijli aur paani ka kharch ismein juda hai ya alag?",
              "Is the electricity and water cost included in this, or separate?"),
            V("यह साफ़ हो जाए तो हिसाब लगा {g_lunga}।",
              "Yah saaf ho jaaye to hisaab laga {g_lunga}.",
              "Once that is clear, I will work out the cost."),
        ),
        L(
            V("न शराब परोसी जाएगी, न देर रात तक आवाज़ रहेगी।",
              "Na sharaab parosi jaayegi, na der raat tak aawaaz rahegi.",
              "No alcohol will be served, and there will be no noise late into the night."),
            V("यह मैं लिखकर दे {g_sakta}।",
              "Yah main likhkar de {g_sakta}.",
              "I can give that in writing."),
        ),
        OPT(
            V("कुर्सियाँ और मेज़ आपकी तरफ़ से मिलेंगी?",
              "Kursiyaan aur mez aapki taraf se milengi?",
              "Will the chairs and tables come from your side?"),
            V("वरना बाहर से मँगवा {g_lunga}।",
              "Warna baahar se mangvaa {g_lunga}.",
              "Otherwise I will hire them from outside."),
        ),
        OPT(
            V("सफ़ाई हम करवा {g_dunga}, यह चिंता मत कीजिए।",
              "Safaai hum karvaa {g_dunga}, yah chinta mat kijiye.",
              "We will have the cleaning done; do not worry about that."),
            V("जमानत वापस मिलनी चाहिए।",
              "Zamaanat waapas milni chaahiye.",
              "The deposit should come back."),
        ),
        OPT(
            V("{people} लोगों के बैठने की जगह है या नहीं?",
              "{people} logon ke baithne ki jagah hai ya nahin?",
              "Is there room to seat {people} people or not?"),
            V("यह भी देख लेना {g_chahta}।",
              "Yah bhi dekh lena {g_chahta}.",
              "I want to look at that as well."),
        ),
        L(
            V("अगर {days} दिन में पक्का नहीं हुआ, तो मैं निजी हॉल देख {g_lunga}।",
              "Agar {days} din mein pakka nahin hua, to main niji hall dekh {g_lunga}.",
              "If it is not confirmed within {days} days, I will look at a private hall."),
            V("अगर {rent} में ही बात बने, तो मैं {d2} को पैसा जमा करा {g_dunga}।",
              "Agar {rent} mein hi baat bane, to main {d2} ko paisa jama kara {g_dunga}.",
              "If it settles at {rent}, I will pay the money on {d2}."),
        ),
        L(
            V("कृपया {phone} पर शर्तें लिखकर भेज दीजिए।",
              "Kripya {phone} par shartein likhkar bhej dijiye.",
              "Please write out the terms and send them to {phone}."),
            V("{phone} पर बता दीजिए कि {d1} ख़ाली है या नहीं।",
              "{phone} par bata dijiye ki {d1} khaali hai ya nahin.",
              "Tell me on {phone} whether {d1} is free or not."),
        ),
    ])


SCENARIOS = [sc_shelter, sc_publictap, sc_playground, sc_hall]
