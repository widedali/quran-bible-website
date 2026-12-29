"""The Compare page: topics with verses from both books.

Only the references and the short notes are written here. The verses themselves are
copied from scripture.db. The notes are drafts: a specialist should check them.
Reference format: "chapter:first-last" for the Quran, "Book chapter:first-last" for the
Bible.
"""

# group, English title, Arabic title, question, Arabic question, Quran, Bible, note
TOPICS = [
    ("Principles", "God is one", "وحدانية الله", "Is God one?", "هل الله واحد؟",
     ["112:1-4", "2:163", "2:255"], ["Deuteronomy 6:4-5", "Isaiah 45:5-6", "Mark 12:29-30"],
     "Both books say that God is one."),
    ("Principles", "Father, Son and Holy Spirit", "الآب والابن والروح القدس",
     "Does God have a son?", "هل لله ابن؟",
     ["4:171", "5:73", "19:35", "112:3"], ["Matthew 3:16-17", "Matthew 28:19", "John 3:16"],
     "The Quran says that God has no son. The New Testament calls Jesus the Son of God. "
     "Jews also read the first part of the Bible and do not accept this."),
    ("Principles", "The basic beliefs", "أصول الإيمان",
     "What must a believer believe?", "بماذا يجب أن يؤمن المؤمن؟",
     ["2:285", "4:136"], ["Hebrews 11:6", "John 3:16", "Romans 10:9-10"],
     "The Quran names belief in God, His angels, His books, His messengers and the Last Day. "
     "The New Testament asks for belief in God and in Jesus, whom God raised from the dead."),
    ("Principles", "Creation", "الخلق", "How does God create the heavens and the earth?",
     "كيف خلق الله السماوات والأرض؟",
     ["7:54", "50:38", "2:117"], ["Genesis 1:1-5", "Genesis 1:31", "Genesis 2:1-3"],
     "Both speak of six days. Genesis says that God rested on the seventh day. The Quran "
     "says that no weariness touched Him."),
    ("Principles", "Angels", "الملائكة", "What do the angels do?", "ماذا تفعل الملائكة؟",
     ["2:97-98", "35:1", "66:6"], ["Psalms 91:11", "Luke 1:26-28", "Hebrews 1:14"],
     "In both, angels serve God and bring messages. Gabriel is named in both."),
    ("Principles", "The first sin", "الخطيئة الأولى",
     "What happens after Adam eats from the tree?", "ماذا حدث بعد أن أكل آدم من الشجرة؟",
     ["7:19-25", "2:37", "20:120-122"], ["Genesis 3:1-7", "Genesis 3:17-24", "Romans 5:12"],
     "In the Quran, Satan tempts both of them, and God turns to Adam in mercy. In Genesis, "
     "the serpent speaks to the woman, and they are sent out of the garden."),
    ("Principles", "Each person's responsibility", "مسؤولية كل إنسان",
     "Does a person carry the sin of another person?", "هل يحمل الإنسان ذنب غيره؟",
     ["6:164", "53:38-39"], ["Ezekiel 18:20", "Romans 5:18-19", "1 Peter 2:24"],
     "The Quran and Ezekiel say that each person answers for his own sin. The New Testament "
     "also says that Christ bore the sins of others."),
    ("Principles", "Forgiveness", "المغفرة", "Does God forgive sins?", "هل يغفر الله الذنوب؟",
     ["39:53", "4:110", "4:48"], ["Psalms 103:8-12", "Isaiah 1:18", "1 John 1:9"],
     "In both, God forgives people who turn to Him."),
    ("Duties and worship", "The basic duties", "الواجبات الأساسية",
     "What are the main duties of a believer?", "ما الواجبات الأساسية للمؤمن؟",
     ["6:151-153", "17:22-39"], ["Exodus 20:1-17", "Matthew 22:37-40", "Micah 6:8"],
     "Both command the worship of God alone and respect for parents. Both forbid murder and "
     "adultery."),
    ("Duties and worship", "The main acts of worship", "أركان العبادة",
     "What are the main acts of worship?", "ما أهم العبادات؟",
     ["2:43", "2:183", "3:97"], ["Matthew 28:19-20", "Acts 2:42", "1 Thessalonians 5:17"],
     "Muslims speak of five pillars: the testimony of faith, prayer, charity, fasting and "
     "pilgrimage. The Quran speaks of them in different verses. The list of five comes from "
     "the hadith, which is not in this database. The New Testament speaks of baptism, prayer "
     "and the breaking of bread."),
    ("Duties and worship", "Prayer", "الصلاة", "How should people pray?", "كيف يصلي الناس؟",
     ["1:1-7", "2:238", "62:9"], ["Matthew 6:5-13", "Daniel 6:10", "1 Thessalonians 5:17"],
     "Both command prayer. The Quran has the Friday prayer and al-Fatiha. The Gospel has the "
     "Lord's Prayer."),
    ("Duties and worship", "Fasting", "الصوم", "What do the books say about fasting?",
     "ماذا يقال عن الصوم؟",
     ["2:183-185", "2:187"], ["Isaiah 58:6-7", "Matthew 4:1-2", "Matthew 6:16-18"],
     "The Quran gives a month, Ramadan. The Gospel speaks of fasting in secret."),
    ("Duties and worship", "Charity", "الصدقة", "Who should receive charity?", "من يستحق الصدقة؟",
     ["9:60", "2:271", "2:177"], ["Deuteronomy 15:11", "Matthew 6:1-4", "Matthew 25:35-40"],
     "Both ask people to help the poor and say that giving in secret is good."),
    ("Duties and worship", "Pilgrimage", "الحج", "Is pilgrimage a duty?", "هل الحج واجب؟",
     ["3:96-97", "22:27-29"], ["Deuteronomy 16:16", "Luke 2:41-42"],
     "The Quran commands the pilgrimage to the House for those who are able. Deuteronomy asks "
     "the men of Israel to go three times a year to the place that God chooses."),
    ("After death and the last time", "Death", "الموت", "What do the books say about death?", "ماذا يقال عن الموت؟",
     ["3:185", "62:8", "32:11"], ["Ecclesiastes 12:7", "Hebrews 9:27", "1 Corinthians 15:21-22"],
     "Both say that every person dies and then faces God."),
    ("After death and the last time", "Life after death", "الحياة بعد الموت",
     "What happens to a person after death?", "ماذا يحدث للإنسان بعد الموت؟",
     ["23:99-100", "39:42"], ["Luke 16:22-26", "Luke 23:43"],
     "Both speak of life after death. The Quran speaks of a barrier until the resurrection. "
     "Luke tells of comfort for Lazarus and suffering for the rich man. Believers explain the "
     "time before the Judgment in different ways."),
    ("After death and the last time", "The last time", "آخر الزمان", "What are the signs of the last time?",
     "ما علامات آخر الزمان؟",
     ["7:187", "27:82", "81:1-14"], ["Matthew 24:3-14", "Matthew 24:36",
                                      "1 Thessalonians 4:16-17"],
     "In both, only God knows the time, and there are great signs before or at the end. The New "
     "Testament says that the Lord Jesus comes down from heaven."),
    ("After death and the last time", "Resurrection and judgment", "البعث والحساب",
     "What happens on the Day of Judgment?", "ماذا يحدث يوم الحساب؟",
     ["99:6-8", "36:78-79", "21:47"], ["Daniel 12:2", "2 Corinthians 5:10",
                                          "Revelation 20:12-13"],
     "Both speak of the dead rising and of a judgment by deeds. In the New Testament, Christ "
     "is the judge in 2 Corinthians 5:10."),
    ("After death and the last time", "Paradise", "الجنة", "What is Paradise like?", "كيف هي الجنة؟",
     ["47:15", "56:15-26", "32:17"], ["Revelation 21:1-4", "Revelation 22:1-5",
                                       "1 Corinthians 2:9"],
     "Both speak of flowing water and of the end of pain. The Quran describes gardens, food "
     "and drink. Revelation describes a holy city with God living among people."),
    ("After death and the last time", "Hell", "جهنم", "What is Hell like?", "كيف هي جهنم؟",
     ["4:56", "15:43-44", "74:26-30"], ["Mark 9:47-48", "Matthew 25:41", "Revelation 20:14-15"],
     "Both speak of fire. The Quran speaks of seven gates and of nineteen who are over it."),
    ("Way of life", "Good conduct", "حسن الخلق", "How should a believer live?",
     "كيف يعيش المؤمن؟",
     ["25:63-72", "31:17-19", "49:11-12"], ["Romans 12:9-21", "Galatians 5:22-23",
                                             "Colossians 3:12-14"],
     "Very similar: be humble, patient and kind, and do not harm other people."),
    ("Way of life", "Marriage", "الزواج", "What do the books say about marriage?",
     "ماذا يقال عن الزواج؟",
     ["30:21", "4:3", "4:19"], ["Genesis 2:24", "Matthew 19:4-6", "Ephesians 5:25-28"],
     "Both speak of love between husband and wife. Quran 4:3 allows up to four wives, with the "
     "condition of justice. In Matthew, Jesus says that the two become one."),
    ("Way of life", "Modesty", "الحشمة", "What do the books say about modest dress?",
     "ماذا يقال عن اللباس المحتشم؟",
     ["24:30-31", "33:59"], ["1 Timothy 2:9-10", "1 Peter 3:3-4"],
     "Both ask for modesty. Believers of each religion explain these verses in different "
     "ways."),
    ("Way of life", "Wine", "الخمر", "Is wine allowed?", "هل الخمر مسموح؟",
     ["2:219", "5:90-91"], ["Psalms 104:14-15", "Ephesians 5:18", "1 Timothy 5:23"],
     "The Quran tells believers to leave strong drink. The Bible warns against being drunk, "
     "but it also speaks of wine as a good thing."),
    ("Way of life", "Interest on money", "الربا", "Is interest on a loan allowed?",
     "هل الربا مسموح؟",
     ["2:275-276"], ["Exodus 22:25", "Deuteronomy 23:19-20", "Luke 6:34-35"],
     "The Quran forbids it. The law of Moses forbids it between Israelites and allows it with a "
     "foreigner. Luke asks people to lend and hope for nothing back."),
    ("Way of life", "Parents", "الوالدان", "How should people treat their parents?",
     "كيف يعامل الإنسان والديه؟",
     ["17:23-24", "31:14-15"], ["Exodus 20:12", "Proverbs 23:22", "Ephesians 6:1-3"],
     "Very similar: both command respect for parents."),
    ("Way of life", "Killing", "القتل", "Is it allowed to kill a person?",
     "هل يجوز قتل إنسان؟",
     ["5:32", "17:33"], ["Genesis 9:6", "Exodus 20:13", "Matthew 5:21-22"],
     "Both forbid murder. Both books also have passages about punishment and war, so one "
     "verse is not the whole subject."),
    ("Way of life", "Justice and truth", "العدل والصدق", "What do the books say about justice?",
     "ماذا يقال عن العدل؟",
     ["4:135", "5:8", "16:90"], ["Exodus 23:1-3", "Leviticus 19:15", "Micah 6:8"],
     "Very similar: be fair to everyone, rich or poor."),
    ("Way of life", "Inheritance", "الميراث", "How is an inheritance divided?",
     "كيف يُقسم الميراث؟",
     ["4:7", "4:11-12", "4:176"], ["Numbers 27:6-11", "Deuteronomy 21:15-17", "Luke 12:13-15"],
     "The Quran gives fixed shares to children, parents, husband or wife, and others. A son "
     "receives the share of two daughters. In the law of Moses, a daughter inherits if there "
     "is no son, and the firstborn son receives a double share. In Luke, Jesus does not "
     "divide an inheritance and warns against greed."),
    ("Way of life", "Forbidden food", "الطعام المحرم", "Which food is forbidden?",
     "ما الطعام المحرم؟",
     ["2:173", "5:3"], ["Leviticus 11:7-8", "Leviticus 17:12", "Acts 10:11-15"],
     "The Quran and Leviticus both forbid pork and blood. Many Christians read Acts 10 as "
     "the end of the food laws."),
    ("Prophets", "Adam", "آدم", "Who is Adam?", "من هو آدم؟",
     ["2:30-37", "15:28-31"], ["Genesis 1:26-28", "Genesis 2:7", "Genesis 2:18-23"],
     "In both, God makes Adam from earth. The Quran adds that the angels bow to him and "
     "that Iblis refuses."),
    ("Prophets", "Noah", "نوح", "Who is saved with Noah?", "من نجا مع نوح؟",
     ["11:36-48", "29:14-15"], ["Genesis 6:13-22", "Genesis 7:11-13", "Genesis 8:4-11"],
     "In the Quran, one son refuses to board and drowns. In Genesis, all three sons are "
     "saved."),
    ("Prophets", "Abraham and his guests", "إبراهيم وضيوفه",
     "Do Abraham's guests eat the food?", "هل أكل ضيوف إبراهيم الطعام؟",
     ["11:69-73", "51:24-30"], ["Genesis 18:1-15"],
     "In the Quran, the guests do not touch the food. In Genesis, they eat. In both, they "
     "announce a son."),
    ("Prophets", "Abraham's sacrifice", "ذبيحة إبراهيم",
     "Which son does Abraham prepare to sacrifice?", "أي ابن قدمه إبراهيم للذبح؟",
     ["37:99-113"], ["Genesis 22:1-14"],
     "Genesis names Isaac. The Quran does not name the son in this passage. Most Muslims "
     "today say that he is Ishmael."),
    ("Prophets", "Lot", "لوط", "What happens to Lot's wife?", "ماذا حدث لامرأة لوط؟",
     ["11:77-83", "66:10"], ["Genesis 19:12-26"],
     "In both, the city is destroyed and Lot's wife is not saved. In Genesis, she looks back "
     "and becomes a pillar of salt."),
    ("Prophets", "Joseph", "يوسف", "How is Joseph proved innocent?", "كيف ثبتت براءة يوسف؟",
     ["12:23-29", "12:50-52"], ["Genesis 39:7-20"],
     "In the Quran, the shirt torn from behind proves his innocence. In Genesis, his garment "
     "is used against him."),
    ("Prophets", "Moses as a child", "موسى وهو طفل", "Who takes the baby Moses?",
     "من أخذ موسى وهو رضيع؟",
     ["28:7-13", "20:38-40"], ["Exodus 2:1-10"],
     "In the Quran, Pharaoh's wife asks to keep him. In Exodus, Pharaoh's daughter finds him."),
    ("Prophets", "Moses and Pharaoh", "موسى وفرعون", "Which signs does God give Moses?",
     "ما الآيات التي أعطاها الله لموسى؟",
     ["20:17-23", "7:103-126", "26:63-66"], ["Exodus 4:1-9", "Exodus 7:8-12",
                                              "Exodus 14:21-28"],
     "Both tell of the staff, the hand and the sea. In the Quran, the hand is white without "
     "harm, and the magicians believe. In Exodus, the hand is leprous."),
    ("Prophets", "God speaks to Moses", "كلام الله مع موسى",
     "To which prophet does God speak directly?", "من هو النبي الذي كلمه الله تكليمًا؟",
     ["4:164", "7:143-144", "19:51-52", "42:51"],
     ["Exodus 33:11", "Numbers 12:6-8", "Deuteronomy 34:10"],
     "Both books say that God speaks to Moses in a special way. The Quran also says how God "
     "speaks to people: by revelation, from behind a veil, or through a messenger. In both "
     "books, God also speaks to other people."),
    ("Prophets", "The golden calf", "العجل الذهبي", "Who makes the golden calf?",
     "من صنع العجل الذهبي؟",
     ["20:85-97", "7:148-152"], ["Exodus 32:1-6", "Exodus 32:21-24"],
     "In the Quran, as-Samiri makes it. In Exodus, Aaron makes it."),
    ("Prophets", "David", "داود", "Who is David?", "من هو داود؟",
     ["2:251", "38:21-26", "21:79-80"], ["1 Samuel 17:45-50", "2 Samuel 12:1-9"],
     "In both, he kills Goliath and becomes king. The story of Bathsheba and Uriah is told in "
     "2 Samuel, and not in the Quran."),
    ("Prophets", "Solomon and the queen", "سليمان والملكة",
     "How does Solomon meet the queen of Sheba?", "كيف التقى سليمان بملكة سبأ؟",
     ["27:20-44"], ["1 Kings 10:1-10"],
     "In the Quran, the hoopoe brings the news, and the queen submits to God. In 1 Kings, she "
     "comes to test him with hard questions."),
    ("Prophets", "Job", "أيوب", "What happens to Job?", "ماذا حدث لأيوب؟",
     ["21:83-84", "38:41-44"], ["Job 1:13-22", "Job 42:10-17"],
     "In both, he suffers, and God gives back what he lost. The Bible has a long book about "
     "him. The Quran is very short."),
    ("Prophets", "Jonah", "يونس", "What happens to Jonah in the sea?",
     "ماذا حدث ليونس في البحر؟",
     ["37:139-148", "21:87-88"], ["Jonah 1:15-17", "Jonah 3:1-10"],
     "In both, a great fish swallows him, and his people believe. The Bible says three days "
     "and three nights. The Quran gives no number."),
    ("Prophets", "Zechariah and John", "زكريا ويحيى", "What sign is given to Zechariah?",
     "ما الآية التي أعطيت لزكريا؟",
     ["19:2-15", "3:38-41"], ["Luke 1:5-22", "Luke 1:57-64"],
     "In both, an old man is promised a son, and he cannot speak. In the Quran, it is for "
     "three nights. In Luke, it is until the child is born and named."),
    ("Prophets", "Mary", "مريم", "What does the angel tell Mary?", "ماذا قال الملاك لمريم؟",
     ["19:16-21", "3:42-47"], ["Luke 1:26-38"],
     "Very similar: a messenger from God announces a son, and she has not known a man."),
    ("Prophets", "The birth of Jesus", "ميلاد عيسى", "Where is Jesus born?", "أين ولد عيسى؟",
     ["19:22-33"], ["Luke 2:4-14", "Matthew 2:1-2"],
     "In the Quran, Mary is near a palm tree, and the baby speaks. In Luke, the baby is laid "
     "in a manger in Bethlehem."),
    ("Prophets", "The miracles of Jesus", "معجزات عيسى", "Which miracles does Jesus do?",
     "ما معجزات عيسى؟",
     ["3:49", "5:110-115"], ["Matthew 11:4-5", "John 2:1-11", "John 11:38-44"],
     "Both say that he heals the blind and lepers and raises the dead. The Quran says it is "
     "by God's leave."),
    ("Prophets", "Jesus and the cross", "عيسى والصليب", "Was Jesus crucified?",
     "هل صُلب عيسى؟",
     ["4:157-158", "3:55"], ["Matthew 27:35-50", "Matthew 28:5-7", "1 Corinthians 15:3-4"],
     "The Quran says that they did not kill or crucify him, and that God raised him to "
     "Himself. The New Testament says that he was crucified, died and rose."),
    ("Prophets", "Muhammad", "محمد", "What is said about Muhammad?", "ماذا يقال عن محمد؟",
     ["33:40", "48:29", "61:6"], ["Deuteronomy 18:18", "John 14:16-17", "John 14:26"],
     "The Quran names him. The Bible does not name him. Some Muslims connect him with these "
     "Bible verses. Christians usually read them about Jesus or the Holy Spirit."),
]

# More example questions for the Ask page. They name one book, so only this book is searched.
# group, question, Arabic question
QUESTIONS = [
    ("Principles", "How many gods are there?", "كم عدد الآلهة؟"),
    ("Principles", "In the Quran, what must a Muslim believe?",
     "في القرآن، بماذا يجب أن يؤمن المسلم؟"),
    ("Principles", "In the Bible, how is a person saved?",
     "في الكتاب المقدس، كيف يخلص الإنسان؟"),
    ("Duties and worship", "In the Quran, what are the duties of a Muslim?",
     "في القرآن، ما واجبات المسلم؟"),
    ("Duties and worship", "In the Bible, what are the two greatest commandments?",
     "في الكتاب المقدس، ما الوصيتان العظميان؟"),
    ("Duties and worship", "In the Quran, what must a person wash before prayer?",
     "في القرآن، ماذا يغسل الإنسان قبل الصلاة؟"),
    ("After death and the last time", "Who knows when the last hour comes?",
     "من يعلم متى تأتي الساعة؟"),
    ("Way of life", "How should people treat orphans?", "كيف يعامل الناس الأيتام؟"),
]
