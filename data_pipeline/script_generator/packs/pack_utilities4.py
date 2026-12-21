# Utilities, fourth set: water meter, gas safety check, theft notice, net metering.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_watermeter(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        dept=S.pick(rng, E.DEPARTMENT),
        bill=rupees(rng.choice([1800, 2600, 3400])),
        usual=rupees(rng.choice([350, 480, 620])),
        meter=S.numeric_code(rng, 9, [4, 5], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        units=num(rng.choice([240, 320, 450])),
        days=small(rng.choice([5, 7, 10])), **g)


sc_watermeter = Scenario(
    "water_meter_reading", "A water bill many times the usual amount",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_watermeter,
    [
        L(
            V("{greet}, {name} {g_bol}, पानी का बिल कई गुना आ गया।",
              "{greet}, {name} {g_bol}, paani ka bill kai guna aa gaya.",
              "{greet}, this is {name}; the water bill has come many times higher."),
            V("{greet}, मैं {name} {g_bol} {city} से, मीटर {meter} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, meter {meter} mera hai.",
              "{greet}, this is {name} from {city}; meter {meter} is mine."),
            V("{d1} को {bill} का बिल आया।",
              "{d1} ko {bill} ka bill aaya.",
              "On {d1} a bill of {bill} came."),
            V("{name} {g_bol}, हर बार {usual} आता था।",
              "{name} {g_bol}, har baar {usual} aata tha.",
              "This is {name}; it used to come to {usual} each time."),
        ),
        L(
            V("मीटर संख्या {meter} है और {locality} में लगा है।",
              "Meter sankhya {meter} hai aur {locality} mein laga hai.",
              "The meter number is {meter} and it is installed in {locality}."),
            V("बिल में {units} इकाई दिखाई गई हैं।",
              "Bill mein {units} ikaai dikhaai gayi hain.",
              "The bill shows {units} units."),
        ),
        L(
            V("घर में चार लोग रहते हैं, इतना पानी नहीं लगता।",
              "Ghar mein chaar log rehte hain, itna paani nahin lagta.",
              "Four people live in the house and that much water is not used."),
            V("न बग़ीचा है, न गाड़ी धोते हैं।",
              "Na bageecha hai, na gaadi dhote hain.",
              "There is no garden and we do not wash a car."),
        ),
        OPT(
            V("कहीं पाइप लीक हो, तो वह भी देख लीजिए।",
              "Kahin pipe leak ho, to wah bhi dekh lijiye.",
              "If a pipe is leaking somewhere, please look at that too."),
            V("सड़क के नीचे पानी बहता दिखता है।",
              "Sadak ke neeche paani behta dikhta hai.",
              "Water can be seen running under the road."),
        ),
        L(
            V("न मीटर बदला गया, न पढ़ने वाला आया।",
              "Na meter badla gaya, na padhne waala aaya.",
              "The meter was not changed, and no reader came."),
            V("{meter} पर एक साल से कोई काम नहीं हुआ।",
              "{meter} par ek saal se koi kaam nahin hua.",
              "No work has been done on {meter} for a year."),
        ),
        OPT(
            V("पड़ोस में सबका बिल पुराने हिसाब से आया है।",
              "Pados mein sabka bill puraane hisaab se aaya hai.",
              "In the neighbourhood everyone bill has come as usual."),
            V("सिर्फ़ मेरा इतना ज़्यादा है।",
              "Sirf mera itna zyaada hai.",
              "Only mine is this high."),
        ),
        OPT(
            V("अगर मीटर ख़राब है, तो बदल दीजिए।",
              "Agar meter kharaab hai, to badal dijiye.",
              "If the meter is faulty, replace it."),
            V("उसका ख़र्च भी मैं दे {g_dunga}।",
              "Uska kharch bhi main de {g_dunga}.",
              "I will pay for that as well."),
        ),
        OPT(
            V("{d2} आख़िरी तारीख़ है।",
              "{d2} aakhiri taareekh hai.",
              "{d2} is the last date."),
            V("उसके बाद जुर्माना लग जाएगा।",
              "Uske baad jurmaana lag jaayega.",
              "After that a penalty will apply."),
        ),
        L(
            V("अगर {days} दिन में जाँच नहीं हुई, तो मैं बिल नहीं भर {g_paunga}।",
              "Agar {days} din mein jaanch nahin hui, to main bill nahin bhar {g_paunga}.",
              "If no inspection happens within {days} days, I will not be able to pay the bill."),
            V("अगर {usual} के हिसाब से बिल बन जाए, तो मैं तुरंत भर {g_dunga}।",
              "Agar {usual} ke hisaab se bill ban jaaye, to main turant bhar {g_dunga}.",
              "If the bill is redone at {usual}, I will pay it at once."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि आदमी कब आएगा।",
              "Kripya {phone} par bata dijiye ki aadmi kab aayega.",
              "Please tell me on {phone} when the man will come."),
            V("जाँच के बाद {phone} पर नया बिल भेज दीजिए।",
              "Jaanch ke baad {phone} par naya bill bhej dijiye.",
              "After the inspection, send the new bill to {phone}."),
        ),
    ])


def b_gassafety(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        company=S.pick(rng, E.COMPANY),
        fee=rupees(rng.choice([150, 250, 400])),
        pipe=rupees(rng.choice([180, 250, 350])),
        conn=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        years=small(rng.choice([4, 6, 8])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_gassafety = Scenario(
    "gas_safety_check", "A gas safety inspection charged but never carried out",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_gassafety,
    [
        L(
            V("{greet}, {name} {g_bol}, गैस की जाँच का पैसा लिया, जाँच नहीं हुई।",
              "{greet}, {name} {g_bol}, gas ki jaanch ka paisa liya, jaanch nahin hui.",
              "{greet}, this is {name}; the gas inspection fee was taken and no inspection happened."),
            V("{greet}, मैं {name} {g_bol} {city} से, कनेक्शन {conn} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, connection {conn} mera hai.",
              "{greet}, this is {name} from {city}; connection {conn} is mine."),
            V("{d1} को आदमी आया और {fee} ले गया।",
              "{d1} ko aadmi aaya aur {fee} le gaya.",
              "On {d1} a man came and took {fee}."),
            V("{name} {g_bol}, उसने कुछ देखा ही नहीं।",
              "{name} {g_bol}, usne kuch dekha hi nahin.",
              "This is {name}; he did not check anything at all."),
        ),
        L(
            V("कनेक्शन संख्या {conn} है और {locality} के पते पर है।",
              "Connection sankhya {conn} hai aur {locality} ke pate par hai.",
              "The connection number is {conn} and it is at the {locality} address."),
            V("पाइप {years} साल पुराना है, बदलना चाहिए।",
              "Pipe {years} saal puraana hai, badalna chaahiye.",
              "The pipe is {years} years old and should be changed."),
        ),
        L(
            V("उसने नया पाइप {pipe} में बेचने की बात की।",
              "Usne naya pipe {pipe} mein bechne ki baat ki.",
              "He talked about selling a new pipe for {pipe}."),
            V("रसीद माँगी तो कोई नहीं दी।",
              "Raseed maangi to koi nahin di.",
              "When I asked for a receipt, none was given."),
        ),
        OPT(
            V("चूल्हे के पास से गैस की गंध आती है।",
              "Chulhe ke paas se gas ki gandh aati hai.",
              "There is a smell of gas near the stove."),
            V("इसीलिए जाँच करवानी चाही थी।",
              "Isiliye jaanch karvaani chaahi thi.",
              "That is exactly why I wanted the inspection."),
        ),
        L(
            V("न मैंने कुछ और सामान ख़रीदा, न काग़ज़ पर दस्तख़त किए।",
              "Na maine kuch aur saamaan khareeda, na kaagaz par dastakhat kiye.",
              "I bought nothing else and signed no paper."),
            V("{conn} पर जाँच दर्ज होनी चाहिए।",
              "{conn} par jaanch darj honi chaahiye.",
              "The inspection should be recorded against {conn}."),
        ),
        OPT(
            V("घर में छोटे बच्चे हैं, डर लगता है।",
              "Ghar mein chhote bachche hain, dar lagta hai.",
              "There are small children at home and it is frightening."),
            V("रसोई में खिड़की भी छोटी है।",
              "Rasoi mein khidki bhi chhoti hai.",
              "The kitchen window is small too."),
        ),
        OPT(
            V("अगर पाइप आपके यहाँ से लेना हो, तो ले {g_lunga}।",
              "Agar pipe aapke yahaan se lena ho, to le {g_lunga}.",
              "If the pipe has to be bought from you, I will buy it."),
            V("पर रसीद मिलनी चाहिए।",
              "Par raseed milni chaahiye.",
              "But a receipt must be given."),
        ),
        OPT(
            V("{d2} को मैं घर पर रह {g_sakta}।",
              "{d2} ko main ghar par reh {g_sakta}.",
              "I can be at home on {d2}."),
            V("किसी जानकार आदमी को भेजिए।",
              "Kisi jaankaar aadmi ko bhejiye.",
              "Send someone who knows the work."),
        ),
        L(
            V("अगर {days} दिन में जाँच नहीं हुई, तो मैं शिकायत दर्ज करा {g_dunga}।",
              "Agar {days} din mein jaanch nahin hui, to main shikaayat darj kara {g_dunga}.",
              "If the inspection does not happen within {days} days, I will register a complaint."),
            V("अगर {fee} की रसीद मिल जाए, तो मुझे कोई शिकायत नहीं।",
              "Agar {fee} ki raseed mil jaaye, to mujhe koi shikaayat nahin.",
              "If a receipt for {fee} is given, I have no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि आदमी कब आएगा।",
              "Kripya {phone} par bata dijiye ki aadmi kab aayega.",
              "Please tell me on {phone} when the man will come."),
            V("तारीख़ तय हो जाए तो {phone} पर भेज दीजिए।",
              "Taareekh tay ho jaaye to {phone} par bhej dijiye.",
              "Once a date is fixed, send it to {phone}."),
        ),
    ])


def b_theftnotice(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 16)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        dept=S.pick(rng, E.DEPARTMENT),
        fine=S.lakh_amount(rng, 1, 3)[0],
        bill=rupees(rng.choice([900, 1400, 2200])),
        conn=S.numeric_code(rng, 10, [4, 3, 3], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        years=small(rng.choice([6, 9, 12])),
        days=small(rng.choice([5, 7, 10])), **g)


sc_theftnotice = Scenario(
    "electricity_notice", "A power theft notice served on the wrong house",
    ["organisations", "amounts", "dates", "digits", "negation", "condition"],
    b_theftnotice,
    [
        L(
            V("{greet}, {name} {g_bol}, बिजली चोरी का नोटिस ग़लत घर पर आया है।",
              "{greet}, {name} {g_bol}, bijli chori ka notice galat ghar par aaya hai.",
              "{greet}, this is {name}; a power theft notice has come to the wrong house."),
            V("{greet}, मैं {name} {g_bol} {city} से, कनेक्शन {conn} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, connection {conn} mera hai.",
              "{greet}, this is {name} from {city}; connection {conn} is mine."),
            V("{d1} को नोटिस मिला, उसमें {fine} माँगा गया है।",
              "{d1} ko notice mila, usmein {fine} maanga gaya hai.",
              "The notice came on {d1} and demands {fine}."),
            V("{name} {g_bol}, {years} साल से बिल समय पर {g_bharta} हूँ।",
              "{name} {g_bol}, {years} saal se bill samay par {g_bharta} hoon.",
              "This is {name}; I have paid the bill on time for {years} years."),
        ),
        L(
            V("कनेक्शन संख्या {conn} है और {locality} में है।",
              "Connection sankhya {conn} hai aur {locality} mein hai.",
              "The connection number is {conn} and it is in {locality}."),
            V("हर महीने क़रीब {bill} का बिल आता है।",
              "Har maheene kareeb {bill} ka bill aata hai.",
              "A bill of about {bill} comes every month."),
        ),
        L(
            V("नोटिस में मकान संख्या दूसरी लिखी है।",
              "Notice mein makaan sankhya doosri likhi hai.",
              "The notice carries a different house number."),
            V("वह घर गली के उस छोर पर है।",
              "Wah ghar gali ke us chhor par hai.",
              "That house is at the other end of the lane."),
        ),
        OPT(
            V("मीटर बाहर दीवार पर लगा है, कोई भी देख सकता है।",
              "Meter baahar deewaar par laga hai, koi bhi dekh sakta hai.",
              "The meter is on the outside wall and anybody can see it."),
            V("उस पर कोई सील नहीं टूटी।",
              "Us par koi seal nahin tooti.",
              "No seal on it is broken."),
        ),
        L(
            V("न मैंने कोई तार जोड़ा, न मीटर छेड़ा।",
              "Na maine koi taar joda, na meter chheda.",
              "I neither hooked a wire nor tampered with the meter."),
            V("{conn} की सब रसीदें मेरे पास हैं।",
              "{conn} ki sab raseeden mere paas hain.",
              "I have all the receipts for {conn}."),
        ),
        OPT(
            V("जाँच करने वाले आए ही नहीं थे।",
              "Jaanch karne waale aaye hi nahin the.",
              "The inspection team had never come."),
            V("फिर नोटिस किस आधार पर बना?",
              "Phir notice kis aadhaar par bana?",
              "So on what basis was the notice made?"),
        ),
        OPT(
            V("अगर मौक़े पर आकर देखना हो, तो आ जाइए।",
              "Agar mauke par aakar dekhna ho, to aa jaaiye.",
              "If you want to come and look on the spot, do come."),
            V("मैं घर पर मिल {g_jaunga}।",
              "Main ghar par mil {g_jaunga}.",
              "You will find me at home."),
        ),
        OPT(
            V("{fine} इतनी बड़ी रक़म है कि मैं दे ही नहीं {g_sakta}।",
              "{fine} itni badi rakam hai ki main de hi nahin {g_sakta}.",
              "{fine} is such a large sum that I simply cannot pay it."),
            V("और देने की कोई वजह भी नहीं है।",
              "Aur dene ki koi wajah bhi nahin hai.",
              "And there is no reason to pay it either."),
        ),
        L(
            V("अगर {days} दिन में नोटिस रद्द नहीं हुआ, तो मुझे अदालत जाना पड़ेगा।",
              "Agar {days} din mein notice radd nahin hua, to mujhe adaalat jaana padega.",
              "If the notice is not withdrawn within {days} days, I will have to go to court."),
            V("अगर {conn} पर जाँच हो जाए, तो सब साफ़ हो जाएगा।",
              "Agar {conn} par jaanch ho jaaye, to sab saaf ho jaayega.",
              "If {conn} is looked into, everything will be clear."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि नोटिस किसने भेजा।",
              "Kripya {phone} par bata dijiye ki notice kisne bheja.",
              "Please tell me on {phone} who sent the notice."),
            V("{d2} तक {phone} पर जवाब दे दीजिए।",
              "{d2} tak {phone} par jawaab de dijiye.",
              "Reply on {phone} by {d2}."),
        ),
    ])


def b_netmeter(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 28)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        dept=S.pick(rng, E.DEPARTMENT),
        cost=S.lakh_amount(rng, 1, 4)[0],
        credit=rupees(rng.choice([900, 1400, 2200])),
        conn=S.numeric_code(rng, 10, [4, 3, 3], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        kw=small(rng.choice([3, 5, 7])),
        months=small(rng.choice([3, 4, 6])),
        days=small(rng.choice([7, 10, 15])), **g)


sc_netmeter = Scenario(
    "solar_net_metering", "A rooftop solar meter not connected to the grid account",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_netmeter,
    [
        L(
            V("{greet}, {name} {g_bol}, छत के सौर पैनल का मीटर नहीं जुड़ा।",
              "{greet}, {name} {g_bol}, chhat ke saur panel ka meter nahin juda.",
              "{greet}, this is {name}; the meter for my rooftop solar is not connected."),
            V("{greet}, मैं {name} {g_bol} {city} से, कनेक्शन {conn} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, connection {conn} mera hai.",
              "{greet}, this is {name} from {city}; connection {conn} is mine."),
            V("{d1} को {kw} किलोवाट का पैनल लगवाया था।",
              "{d1} ko {kw} kilowatt ka panel lagvaaya tha.",
              "On {d1} I had a {kw}-kilowatt panel installed."),
            V("{name} {g_bol}, {months} महीने हो गए, कोई छूट नहीं मिली।",
              "{name} {g_bol}, {months} maheene ho gaye, koi chhoot nahin mili.",
              "This is {name}; {months} months have passed and no credit has come."),
        ),
        L(
            V("कनेक्शन संख्या {conn} है और {locality} में है।",
              "Connection sankhya {conn} hai aur {locality} mein hai.",
              "The connection number is {conn} and it is in {locality}."),
            V("पैनल पर क़रीब {cost} ख़र्च किया था।",
              "Panel par kareeb {cost} kharch kiya tha.",
              "I had spent about {cost} on the panel."),
        ),
        L(
            V("बिजली बन रही है, पर बिल में कुछ नहीं घटा।",
              "Bijli ban rahi hai, par bill mein kuch nahin ghata.",
              "Power is being generated, but nothing has come off the bill."),
            V("हिसाब से क़रीब {credit} की छूट बननी चाहिए।",
              "Hisaab se kareeb {credit} ki chhoot banni chaahiye.",
              "By my reckoning about {credit} of credit should be due."),
        ),
        OPT(
            V("लगाने वाली कंपनी कहती है कि उसका काम पूरा है।",
              "Lagaane waali company kehti hai ki uska kaam poora hai.",
              "The installer says their work is complete."),
            V("विभाग का मीटर लगना बाक़ी है।",
              "Vibhaag ka meter lagna baaki hai.",
              "The department meter is still to be fitted."),
        ),
        L(
            V("न मैंने कोई तार ख़ुद जोड़ा, न काग़ज़ में कुछ छिपाया।",
              "Na maine koi taar khud joda, na kaagaz mein kuch chhipaaya.",
              "I neither wired anything myself nor hid anything in the papers."),
            V("{conn} पर सब आवेदन जमा हैं।",
              "{conn} par sab aavedan jama hain.",
              "All the applications are on file against {conn}."),
        ),
        OPT(
            V("{dept} में दो बार जा {g_chuka} हूँ।",
              "{dept} mein do baar ja {g_chuka} hoon.",
              "I have been to {dept} twice."),
            V("हर बार कहा जाता है कि मीटर नहीं आया।",
              "Har baar kaha jaata hai ki meter nahin aaya.",
              "Each time I am told the meter has not arrived."),
        ),
        OPT(
            V("अगर मीटर मैं ख़ुद ख़रीद {g_sakta}, तो बता दीजिए।",
              "Agar meter main khud khareed {g_sakta}, to bata dijiye.",
              "If I can buy the meter myself, do tell me."),
            V("मैं ख़रीदकर जमा करा {g_dunga}।",
              "Main khareedkar jama kara {g_dunga}.",
              "I will buy it and hand it in."),
        ),
        OPT(
            V("{cost} क़र्ज़ लेकर लगवाया था।",
              "{cost} karz lekar lagvaaya tha.",
              "I had it installed by taking a loan of {cost}."),
            V("किस्त हर महीने जा रही है।",
              "Kist har maheene ja rahi hai.",
              "The instalment goes out every month."),
        ),
        L(
            V("अगर {days} दिन में मीटर नहीं लगा, तो मैं ऊपर शिकायत कर {g_dunga}।",
              "Agar {days} din mein meter nahin laga, to main oopar shikaayat kar {g_dunga}.",
              "If the meter is not fitted within {days} days, I will complain higher up."),
            V("अगर {d2} तक जुड़ जाए, तो मुझे कोई शिकायत नहीं।",
              "Agar {d2} tak jud jaaye, to mujhe koi shikaayat nahin.",
              "If it is connected by {d2}, I have no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि मीटर कब आएगा।",
              "Kripya {phone} par bata dijiye ki meter kab aayega.",
              "Please tell me on {phone} when the meter will come."),
            V("तारीख़ तय हो जाए तो {phone} पर भेज दीजिए।",
              "Taareekh tay ho jaaye to {phone} par bhej dijiye.",
              "Once a date is fixed, send it to {phone}."),
        ),
    ])


SCENARIOS = [sc_watermeter, sc_gassafety, sc_theftnotice, sc_netmeter]
